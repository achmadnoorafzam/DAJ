"""Scene types, transitions and the timeline that turns (t) into a finished frame."""
import math

import cv2
import numpy as np

from engine import (CREAM, CRIMSON, DEEP, GOLD, KB, Bokeh, Layer, Particles, card_layer, clamp, ease_in, ease_io,
                    ease_out, hex_rgb, kb_render, lerp, light_leak, ornament, paragraph_layers, screen, smooth, text_layer,
                    unsharp)


def gradient_bg(W, H, inner=CRIMSON, outer=DEEP, cy=0.45):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (0.75 * max(W, H))) ** 2 + ((yy - H * cy) / (0.75 * max(W, H))) ** 2)
    f = np.clip(r / 0.85, 0, 1) ** 1.3
    return (inner * (1 - f[..., None]) + outer * f[..., None]).astype(np.float32)


class Scene:
    """t0/t1: nominal boundaries; v0/v1: visible span (extended by transitions), set by Timeline."""
    entrance = False

    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.v0, self.v1 = t0, t1

    def u(self, t):
        return clamp((t - self.v0) / max(1e-6, self.v1 - self.v0))

    def render(self, t):
        raise NotImplementedError

    def release(self):
        """Drop cached pixels once the scene is behind the playhead."""


# ------------------------------------------------------------------ photo scenes
class Full(Scene):
    def __init__(self, t0, t1, assets, key, kb, W, H):
        super().__init__(t0, t1)
        self.kb, self.W, self.H = kb, W, H
        self.assets, self.key = assets, key

    @property
    def src(self):
        return self.assets.panel_src(self.key, self.W, self.H, self.kb.zmax)

    def render(self, t):
        z, fx, fy = self.kb.at(self.u(t))
        return kb_render(self.src, self.W, self.H, self.kb.zmax, z, fx, fy), None


class Split(Scene):
    """n photos side by side (landscape canvas) or stacked (portrait canvas); panels slide in when
    the incoming transition is 'reveal'."""

    def __init__(self, t0, t1, assets, keys, kbs, W, H, axis='x', line=3, dur=0.75, stagger=0.11, dirs=None):
        super().__init__(t0, t1)
        n = len(keys)
        self.W, self.H, self.axis, self.line, self.dur, self.stagger = W, H, axis, line, dur, stagger
        total = W if axis == 'x' else H
        edges = [round(total * k / n) for k in range(n + 1)]
        self.rects = []
        for k in range(n):
            if axis == 'x':
                self.rects.append((edges[k], 0, edges[k + 1] - edges[k], H))
            else:
                self.rects.append((0, edges[k], W, edges[k + 1] - edges[k]))
        self.kbs = kbs
        self.assets, self.keys = assets, keys
        self.dirs = dirs or [(-1) ** k for k in range(n)]

    @property
    def srcs(self):
        return [self.assets.panel_src(key, r[2], r[3], kb.zmax) for key, r, kb in zip(self.keys, self.rects, self.kbs)]

    def progress(self, t, k):
        if not self.entrance:
            return 1.0
        return ease_out((t - self.t0 - k * self.stagger) / self.dur)

    def render(self, t):
        W, H = self.W, self.H
        frame = np.zeros((H, W, 3), np.float32)
        entering = self.entrance and t < self.t0 + self.dur + self.stagger * (len(self.rects) - 1)
        alpha = np.zeros((H, W, 1), np.float32) if entering else None
        u = self.u(t)
        ps = []
        for k, ((x, y, w, h), src, kb, d) in enumerate(zip(self.rects, self.srcs, self.kbs, self.dirs)):
            p = self.progress(t, k)
            ps.append(p)
            if p <= 0:
                continue
            z, fx, fy = kb.at(u)
            img = kb_render(src, w, h, kb.zmax, z, fx, fy)
            off = (1 - p) * (H if self.axis == 'x' else W) * d
            if self.axis == 'x':
                M = np.float32([[1, 0, x], [0, 1, off]])
            else:
                M = np.float32([[1, 0, off], [0, 1, y]])
            if abs(off) < 0.01:
                frame[y:y + h, x:x + w] = img
                if alpha is not None:
                    alpha[y:y + h, x:x + w] = 1
            else:
                frame += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                if alpha is not None:
                    alpha[..., 0] += cv2.warpAffine(np.ones((h, w), np.float32), M, (W, H), flags=cv2.INTER_LINEAR,
                                                     borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        # gold dividers
        for k in range(1, len(self.rects)):
            p = min(ps[k - 1], ps[k])
            if p <= 0:
                continue
            x, y, w, h = self.rects[k]
            lw = self.line
            if self.axis == 'x':
                L = int(round(H * p))
                y0 = (H - L) // 2
                frame[y0:y0 + L, x - lw // 2:x - lw // 2 + lw] = GOLD
                if alpha is not None:
                    alpha[y0:y0 + L, x - lw // 2:x - lw // 2 + lw] = 1
            else:
                L = int(round(W * p))
                x0 = (W - L) // 2
                frame[y - lw // 2:y - lw // 2 + lw, x0:x0 + L] = GOLD
                if alpha is not None:
                    alpha[y - lw // 2:y - lw // 2 + lw, x0:x0 + L] = 1
        if alpha is not None:
            np.clip(alpha, 0, 1, out=alpha)
        return frame, alpha


class CardScene(Scene):
    """Background (gradient or blurred photo) + bokeh + dust + animated elements.

    element: dict(layer, x, y, t_in, dur, kind in {'rise','scale','fade','grow'}, t_out, sweep_at, dy, s0, blur0)
    """

    def __init__(self, t0, t1, W, H, bg=None, bg_zoom=(1.0, 1.06), particles=110, bokeh=14, seed=1,
                 elements=None, photo_card=None, burst_at=None, dust=1.0, bokeh_alpha=0.10):
        super().__init__(t0, t1)
        self.W, self.H = W, H
        self._bg_src, self._bg = bg, None
        self.bg_zoom = bg_zoom
        self.parts = Particles(W, H, n=particles, seed=seed) if particles else None
        self.bok = Bokeh(W, H, n=bokeh, seed=seed + 7, alpha=bokeh_alpha) if bokeh else None
        self.elements = elements or []
        self.photo_card = photo_card
        self.burst_at = burst_at
        self.dust = dust
        if burst_at is not None:
            rng = np.random.default_rng(seed + 99)
            n = 140
            ang = rng.uniform(0, 2 * math.pi, n)
            spd = rng.uniform(250, 1100, n)
            self.bvx, self.bvy = np.cos(ang) * spd, np.sin(ang) * spd * 0.6
            self.br = rng.uniform(1.2, 4.0, n)
            self.bb = rng.uniform(0.4, 1.0, n)

    @property
    def bg(self):
        if self._bg is None:
            src = self._bg_src
            self._bg = gradient_bg(self.W, self.H) if src is None else src() if callable(src) else src
        return self._bg

    def release(self):
        self._bg = None

    def background(self, t):
        u = self.u(t)
        bg = self.bg
        bh, bw = bg.shape[:2]
        if bh == self.H and bw == self.W and self.bg_zoom is None:
            return bg.copy()
        z = lerp(self.bg_zoom[0], self.bg_zoom[1], u) if self.bg_zoom else 1.0
        s = max(self.W / bw, self.H / bh) * z
        M = np.float32([[1 / s, 0, bw / 2 - self.W / (2 * s)], [0, 1 / s, bh / 2 - self.H / (2 * s)]])
        return cv2.warpAffine(bg, M, (self.W, self.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                              borderMode=cv2.BORDER_REFLECT101)

    def render(self, t):
        frame = self.background(t)
        lt = t - self.t0
        if self.bok:
            self.bok.draw(frame, t)
        if self.photo_card:
            self.photo_card(frame, t)
        if self.parts:
            self.parts.draw(frame, t + 40, self.dust)
        if self.burst_at is not None:
            from engine import add_sprite, blob
            dt = t - self.burst_at
            if 0 <= dt < 2.5:
                k = 2.2
                d = (1 - math.exp(-k * dt)) / k
                fade = math.exp(-dt * 1.6)
                cx, cy = self.W / 2, self.H * 0.5
                for vx, vy, r, b in zip(self.bvx, self.bvy, self.br, self.bb):
                    add_sprite(frame, blob(round(r * 2) / 2), cx + vx * d, cy + vy * d + 30 * dt * dt,
                               hex_rgb('#ffe3a3') * (b * fade * 0.9))
        for e in self.elements:
            draw_element(frame, e, t)
        return frame, None


def draw_element(frame, e, t):
    t_in = e.get('t_in', 0.0)
    dur = e.get('dur', 0.8)
    p = (t - t_in) / dur
    if p <= 0:
        return
    op = ease_out(p) if e.get('kind') != 'scale' else smooth(p * 1.6)
    t_out = e.get('t_out')
    if t_out is not None:
        op *= 1 - smooth((t - t_out) / e.get('out_dur', 0.6))
    if op <= 0.003:
        return
    x, y = e['x'], e['y']
    if e.get('align') == 'left':
        L0 = e['layer']
        x = x - getattr(L0, 'padx', 0) + L0.w / 2
    kind = e.get('kind', 'rise')
    scale, blur = 1.0, 0.0
    if kind == 'rise':
        y += (1 - ease_out(p)) * e.get('dy', 26)
        blur = (1 - ease_out(p)) * e.get('blur0', 4)
    elif kind == 'scale':
        s0 = e.get('s0', 1.12)
        scale = lerp(s0, 1.0, ease_out(p))
        blur = (1 - ease_out(p * 1.3)) * e.get('blur0', 8)
    elif kind == 'drift':
        y += (1 - ease_out(p)) * e.get('dy', 26)
        x += (t - t_in) * e.get('vx', 0)
    if t_out is not None and t > t_out:
        y -= smooth((t - t_out) / e.get('out_dur', 0.6)) * e.get('out_dy', 14)
    sweep = None
    if e.get('sweep_at') is not None:
        sp = (t - e['sweep_at']) / e.get('sweep_dur', 1.1)
        if 0 <= sp <= 1:
            sweep = lerp(-0.15, 1.15, ease_io(sp))
    if kind == 'grow':                                  # ornament revealed from the centre
        L = e['layer']
        g = ease_out(p)
        w = max(1, int(L.w * g))
        x0 = (L.w - w) // 2
        sub = Layer(L.rgb[:, x0:x0 + w], L.a[:, x0:x0 + w])
        sub.draw(frame, x, y, op)
        return
    e['layer'].draw(frame, x, y, op, scale=scale, blur=blur, sweep=sweep)


class PortraitCard(CardScene):
    """Portrait photo as a framed card (Ken Burns inside) over its own blurred copy, optional text."""

    def __init__(self, t0, t1, assets, key, kb, W, H, card_h, cx, cy, elements=None, seed=5, **kw):
        bg = lambda: assets.blurred_cover(key, W, H, dark=0.36)
        super().__init__(t0, t1, W, H, bg=bg, particles=kw.pop('particles', 40), bokeh=kw.pop('bokeh', 6), seed=seed,
                         elements=elements, dust=kw.pop('dust', 0.6), **kw)
        iw, ih = assets.size(key)
        ar = iw / ih
        self.cw, self.ch = int(round(card_h * ar)), card_h
        self.cw -= self.cw % 2
        self.kb, self.key, self.cx, self.cy, self.assets = kb, key, cx, cy, assets
        self.photo_card = self._card

    @property
    def src(self):
        return self.assets.panel_src(self.key, self.cw, self.ch, self.kb.zmax)

    def _card(self, frame, t):
        z, fx, fy = self.kb.at(self.u(t))
        img = kb_render(self.src, self.cw, self.ch, self.kb.zmax, z, fx, fy)
        L = card_layer(img)
        p = ease_out((t - self.v0) / 0.9)
        L.draw(frame, self.cx, self.cy + (1 - p) * 30, opacity=1.0, scale=lerp(1.0, 1.025, self.u(t)))


class ClipScene(Scene):
    """Portrait clip in a framed panel over a blurred, darkened copy of itself (landscape canvas),
    or full-bleed (portrait canvas)."""

    def __init__(self, t0, t1, loader, W, H, fps=30, panel=True, zoom=(1.0, 1.05), panel_w=608):
        super().__init__(t0, t1)
        self.loader, self._frames = loader, None
        self.W, self.H, self.fps, self.panel, self.zoom = W, H, fps, panel, zoom
        if panel:
            pad = 60
            m = np.zeros((H + 2 * pad, W + 2 * pad), np.float32)
            x0 = (W - panel_w) // 2
            m[pad:pad + H, pad + x0:pad + x0 + panel_w] = 1
            sh = cv2.GaussianBlur(m, (0, 0), 30)[pad:pad + H, pad:pad + W]
            self.shadow = (1 - 0.7 * sh)[..., None].astype(np.float32)
            self.x0 = x0

    @property
    def frames(self):
        if self._frames is None:
            self._frames = self.loader(self.v1 - self.v0)
        return self._frames

    def release(self):
        self._frames = None

    def render(self, t):
        idx = int(clamp((t - self.v0) * self.fps, 0, len(self.frames) - 1))
        f = self.frames[idx].astype(np.float32) / 255.0
        u = self.u(t)
        z = lerp(self.zoom[0], self.zoom[1], u)
        fh, fw = f.shape[:2]
        if not self.panel:
            s = max(self.W / fw, self.H / fh) * z
            M = np.float32([[1 / s, 0, fw / 2 - self.W / (2 * s)], [0, 1 / s, fh / 2 - self.H / (2 * s)]])
            return cv2.warpAffine(f, M, (self.W, self.H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                                  borderMode=cv2.BORDER_REFLECT101), None
        sm = cv2.resize(f, (fw // 4, fh // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 5)
        s = max(self.W / fw, self.H / fh) * 1.08
        bg = cv2.resize(sm, (int(fw * s), int(fh * s)), interpolation=cv2.INTER_CUBIC)
        by0, bx0 = (bg.shape[0] - self.H) // 2, (bg.shape[1] - self.W) // 2
        bg = bg[by0:by0 + self.H, bx0:bx0 + self.W]
        l = (bg @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        frame = ((l + 0.7 * (bg - l)) * 0.50 * np.array([1.0, 0.86, 0.74], np.float32) + CRIMSON * 0.30) * self.shadow
        frame = np.ascontiguousarray(frame, np.float32)
        Mz = np.float32([[1 / z, 0, fw / 2 * (1 - 1 / z)], [0, 1 / z, fh / 2 * (1 - 1 / z)]])
        pan = cv2.warpAffine(f, Mz, (fw, fh), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT101)
        frame[:, self.x0:self.x0 + fw] = pan
        frame[:, self.x0 - 2:self.x0] = GOLD
        frame[:, self.x0 + fw:self.x0 + fw + 2] = GOLD
        return frame, None


# ------------------------------------------------------------------ captions (lower thirds)
class Caption:
    def __init__(self, t_in, t_out, title, sub=None, W=1920, H=1080, x=110, y=None, fonts=None, align='left',
                 size=30, sub_size=34, shade='bottom'):
        self.t_in, self.t_out, self.W, self.H = t_in, t_out, W, H
        self.x = x
        self.y = y if y is not None else H - 150
        self.align = align
        self.title = text_layer(title, fonts['sans_semibold'], size, tracking=4, fill='#f5ecd9', shadow=0.75)
        self.sub = text_layer(sub, fonts['serif_italic'], sub_size, wght=600, fill='gold', shadow=0.75) if sub else None
        bar = np.zeros((3, 96, 1), np.float32) + 1
        bar[..., 0] *= np.clip(1.15 - np.linspace(0, 1, 96, dtype=np.float32) ** 3, 0, 1)
        self.bar = Layer(bar * GOLD, bar)
        sh_h = max(380, H - self.y + 230)
        yy = np.linspace(0, 1, sh_h, dtype=np.float32)
        top = (sh_h - (H - self.y + 120)) / sh_h          # fully dark from ~120px above the title down
        self.shade = (np.clip(yy / max(0.05, top + 0.25), 0, 1) ** 1.4 * 0.62)[:, None, None]
        self.shade_mode = shade
        if shade == 'band':
            # local soft band behind a mid-frame caption: feathered top/bottom, fading out to the right
            y0, y1 = int(self.y - 100), int(self.y + 88)
            n = y1 - y0
            v = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 46.0, 0, 1).astype(np.float32)
            v = v * v * (3 - 2 * v)
            tw = max(self.title.w, self.sub.w if self.sub else 0)
            xw = int(min(W, x + tw + 260))
            hz = np.clip((xw - np.arange(xw)) / 340.0, 0, 1).astype(np.float32)
            hz = hz * hz * (3 - 2 * hz)
            self.band = (v[:, None] * hz[None, :] * 0.58)[..., None]
            self.band_y0 = max(0, y0)

    def draw(self, frame, t):
        p = (t - self.t_in) / 0.7
        if p <= 0 or t > self.t_out + 0.6:
            return
        op = ease_out(p) * (1 - smooth((t - self.t_out) / 0.5))
        if op <= 0.003:
            return
        H = self.H
        if self.shade_mode == 'band':
            b = self.band
            region = frame[self.band_y0:self.band_y0 + b.shape[0], :b.shape[1]]
            region *= (1 - b[:region.shape[0]] * op)
        else:
            sh = self.shade
            region = frame[H - sh.shape[0]:H]
            region *= (1 - sh * op)
        x = self.x
        slide = (1 - ease_out(p)) * -24
        gp = ease_out((t - self.t_in) / 0.5)
        bw = max(1, int(self.bar.w * gp))
        bar = Layer(self.bar.rgb[:, :bw], self.bar.a[:, :bw])
        bar.draw(frame, x + bw / 2, self.y - 40, op)
        self.title.draw(frame, x - self.title.padx + self.title.w / 2 + slide, self.y, op)
        if self.sub:
            sp = ease_out((t - self.t_in - 0.15) / 0.7)
            self.sub.draw(frame, x - self.sub.padx + self.sub.w / 2 + slide * 0.6, self.y + 48, op * sp)


# ------------------------------------------------------------------ transitions & timeline
def zoom_frame(img, s, cx=None, cy=None):
    H, W = img.shape[:2]
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


def radial_blur_zoom(img, s, spread=0.035, taps=4):
    acc = np.zeros_like(img)
    for k in range(taps):
        acc += zoom_frame(img, s * (1 + spread * k / max(1, taps - 1)))
    return acc / taps


WARM_WHITE = hex_rgb('#fff6e6')


class Timeline:
    def __init__(self, W, H, scenes, transitions, captions=(), end=None, fade_out=2.2, fade_in=0.8):
        """transitions: dict index k (scene k-1 -> k) -> (kind, duration)."""
        self.W, self.H, self.scenes, self.captions = W, H, scenes, list(captions)
        self.tr = {}
        for k in range(1, len(scenes)):
            kind, d = transitions.get(k, ('dissolve', 0.7))
            tb = scenes[k].t0
            if kind in ('reveal',):
                w0, w1 = tb, tb + d
                scenes[k].entrance = True
            elif kind == 'cut':
                w0, w1 = tb, tb
            else:
                w0, w1 = tb - d / 2, tb + d / 2
            self.tr[k] = (kind, w0, w1, tb)
            scenes[k - 1].v1 = max(scenes[k - 1].v1, w1)
            scenes[k].v0 = min(scenes[k].v0, w0)
        self.end = end if end is not None else scenes[-1].t1
        self.fade_out, self.fade_in = fade_out, fade_in

    def raw(self, t):
        sc = self.scenes
        i = 0
        while i + 1 < len(sc) and t >= sc[i + 1].t0:
            i += 1
        # check transition into scene i (window may extend after t0) or into i+1 (window starts before t0)
        for k in (i, i + 1):
            if k in self.tr:
                kind, w0, w1, tb = self.tr[k]
                if w0 <= t < w1:
                    return self.blend(kind, sc[k - 1], sc[k], t, w0, w1, tb)
        f, a = sc[i].render(t)
        return f

    def blend(self, kind, A, B, t, w0, w1, tb):
        p = (t - w0) / max(1e-6, w1 - w0)
        if kind == 'reveal':
            fa, _ = A.render(t)
            fb, ab = B.render(t)
            if ab is None:
                return fb
            return fa * (1 - ab) + fb * ab
        fa, _ = A.render(t)
        fb, _ = B.render(t)
        if kind == 'dissolve':
            return lerp(fa, fb, ease_io(p))
        if kind == 'leak':
            out = lerp(fa, fb, ease_io(p))
            k = math.sin(math.pi * p) ** 1.5
            return screen(out, light_leak(self.W, self.H, t * 0.6, seed=int(tb * 10) % 97, strength=0.85 * k))
        if kind == 'flash':
            out = fa if t < tb else fb
            if t < tb:
                f = clamp(p / 0.5) ** 3
            else:
                f = math.exp(-(t - tb) * 7.0)
            return out + (WARM_WHITE - out) * (0.92 * f)
        if kind == 'push':
            e = ease_io(p)
            W = self.W
            off = e * W
            speed = math.sin(math.pi * p)
            out = np.zeros_like(fa)
            Ma = np.float32([[1, 0, -off], [0, 1, 0]])
            Mb = np.float32([[1, 0, W - off], [0, 1, 0]])
            out += cv2.warpAffine(fa, Ma, (W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            out += cv2.warpAffine(fb, Mb, (W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            kb = int(1 + 70 * speed)
            if kb > 2:
                out = cv2.blur(out, (kb, 1))
            return out
        if kind == 'zoom':
            if p < 0.5:
                q = p / 0.5
                img = radial_blur_zoom(fa, 1 + 0.35 * ease_in(q), spread=0.06 * q)
            else:
                q = (p - 0.5) / 0.5
                img = radial_blur_zoom(fb, 1 + 0.25 * (1 - ease_out(q)), spread=0.05 * (1 - q))
            f = math.exp(-((p - 0.5) / 0.16) ** 2) * 0.40
            return img + (WARM_WHITE - img) * f
        if kind == 'cut':
            return fb
        return lerp(fa, fb, p)

    def frame(self, t):
        f = self.raw(t)
        for c in self.captions:
            c.draw(f, t)
        if t < self.fade_in:
            f = f * ease_io(t / self.fade_in)
        if t > self.end - self.fade_out:
            f = f * (1 - ease_io((t - (self.end - self.fade_out)) / self.fade_out))
        return f


# ------------------------------------------------------------------ uncropped photo cards (portrait canvas)
def fit_size(iw, ih, max_w, max_h):
    """Largest even-sized w x h with the photo's aspect ratio inside max_w x max_h (no cropping)."""
    s = min(max_w / iw, max_h / ih)
    w, h = int(round(iw * s)), int(round(ih * s))
    return w - w % 2, h - h % 2


def photo_card(assets, key, w, h, sharpen=0.30):
    img = cv2.resize(assets.photo(key), (w, h), interpolation=cv2.INTER_AREA)
    return card_layer(unsharp(img, 0.8, sharpen))


class Gallery(CardScene):
    """Whole photos (never cropped) as gold-framed cards over a blurred copy of the first one.

    slots: dicts with key, cx, cy, w, h (card centre and photo size in px) and optional ex, ey (entrance offset).
    Cards slide in staggered, then breathe (slow zoom about their own centre) and drift apart slightly."""

    def __init__(self, t0, t1, assets, slots, W, H, bg_key=None, bg_dark=0.30, zoom=(1.0, 1.03), enter=0.95,
                 stagger=0.15, lead=0.35, drift=12, elements=None, seed=5, **kw):
        bg_key = bg_key or slots[0]['key']
        super().__init__(t0, t1, W, H, bg=lambda: assets.blurred_cover(bg_key, W, H, dark=bg_dark),
                         particles=kw.pop('particles', 45), bokeh=kw.pop('bokeh', 8), seed=seed, elements=elements,
                         dust=kw.pop('dust', 0.55), **kw)
        self.assets, self.slots = assets, slots
        self.zoom, self.enter, self.stagger, self.lead, self.drift = zoom, enter, stagger, lead, drift
        self._cards = None
        self.photo_card = self._draw_cards

    @property
    def cards(self):
        if self._cards is None:
            zm = max(self.zoom)
            self._cards = [photo_card(self.assets, s['key'], int(round(s['w'] * zm)), int(round(s['h'] * zm)))
                           for s in self.slots]
        return self._cards

    def release(self):
        super().release()
        self._cards = None

    def _draw_cards(self, frame, t):
        u = self.u(t)
        zm = max(self.zoom)
        z = lerp(self.zoom[0], self.zoom[1], 0.5 * u + 0.5 * ease_io(u))
        n = len(self.slots)
        for k, (s, L) in enumerate(zip(self.slots, self.cards)):
            p = ease_out((t - (self.t0 - self.lead) - k * self.stagger) / self.enter)
            if p <= 0:
                continue
            side = -1 if k % 2 == 0 else 1
            ex, ey = s.get('ex', 90 * side), s.get('ey', 0)
            dx = (u - 0.5) * self.drift * (side if n > 1 else 0)
            L.draw(frame, s['cx'] + (1 - p) * ex + dx, s['cy'] + (1 - p) * ey, opacity=smooth(p * 1.35),
                   scale=(z / zm) * lerp(0.965, 1.0, p))


def stack(assets, keys, W=1080, cy=None, gap=44, max_w=(900, 900), max_h=(700, 700), label_gap=None, top=None):
    """Vertical stack of whole photos; returns slots plus the y centre of the gap (for a label)."""
    sizes = [fit_size(*assets.size(k), mw, mh) for k, mw, mh in zip(keys, max_w, max_h)]
    g = label_gap if label_gap is not None else gap
    total = sum(h for _, h in sizes) + g * (len(keys) - 1)
    y = (cy - total / 2) if top is None else top
    slots, gaps = [], []
    for i, (k, (w, h)) in enumerate(zip(keys, sizes)):
        slots.append(dict(key=k, cx=W / 2, cy=y + h / 2, w=w, h=h))
        y += h
        if i < len(keys) - 1:
            gaps.append(y + g / 2)
            y += g
    return slots, gaps


class QuoteCard(CardScene):
    """One passage of the speech: whole photo as a framed card above, the words revealed line by line below."""

    def __init__(self, t0, t1, assets, key, W, H, text, fontpath, size=50, wght=None, max_w=900,
                 box=(540, 650, 900, 660), text_cy=1255, text_top=None, line_h=None, lead=0.35, text_in=0.40,
                 text_out=0.55,
                 line_stagger=0.16, zoom=(1.0, 1.025), seed=21, bg_dark=0.24, **kw):
        super().__init__(t0, t1, W, H, bg=lambda: assets.blurred_cover(key, W, H, dark=bg_dark),
                         particles=kw.pop('particles', 34), bokeh=kw.pop('bokeh', 6), seed=seed,
                         dust=kw.pop('dust', 0.45), **kw)
        self.assets, self.key = assets, key
        iw, ih = assets.size(key)
        self.bx, self.by, mw, mh = box
        self.cw, self.ch = fit_size(iw, ih, mw, mh)
        self.text, self.fontpath, self.size, self.wght, self.max_w = text, fontpath, size, wght, max_w
        self.text_cy, self.text_top, self.line_h = text_cy, text_top, line_h or round(size * 1.36)
        self.lead, self.text_in, self.text_out, self.line_stagger, self.zoom = lead, text_in, text_out, line_stagger, zoom
        self._card, self._shade = None, None
        self.photo_card = self._draw_card

    def build_text(self):
        lines = paragraph_layers(self.text, self.fontpath, self.size, self.max_w, wght=self.wght)
        n, lh = len(lines), self.line_h
        top = self.text_top if self.text_top is not None else self.text_cy - n * lh / 2
        self.elements = [dict(layer=L, x=self.W / 2, y=top + (k + 0.5) * lh, t_in=self.t0 + self.text_in + k * self.line_stagger,
                              dur=0.85, kind='rise', dy=16, blur0=3, t_out=self.t1 - self.text_out, out_dur=0.42, out_dy=10)
                         for k, L in enumerate(lines)]
        return n

    @property
    def card(self):
        if self._card is None:
            zm = max(self.zoom)
            self._card = photo_card(self.assets, self.key, int(round(self.cw * zm)), int(round(self.ch * zm)))
        return self._card

    def release(self):
        super().release()
        self._card, self._shade, self.elements = None, None, []

    def background(self, t):
        f = super().background(t)
        if self._shade is None:       # deeper tone behind the words (and a touch under the header)
            y = np.arange(self.H, dtype=np.float32)
            v = np.clip((y - 930) / 260, 0, 1)
            v = v * v * (3 - 2 * v) * 0.40 + np.clip((300 - y) / 260, 0, 1) ** 2 * 0.25
            self._shade = (1 - v)[:, None, None].astype(np.float32)
        return f * self._shade

    def render(self, t):
        if not self.elements:
            self.build_text()
        return super().render(t)

    def _draw_card(self, frame, t):
        zm = max(self.zoom)
        u = self.u(t)
        p = ease_out((t - (self.t0 - self.lead)) / 0.95)
        if p <= 0:
            return
        z = lerp(self.zoom[0], self.zoom[1], u)
        self.card.draw(frame, self.bx, self.by + (1 - p) * 28, opacity=smooth(p * 1.3), scale=(z / zm) * lerp(0.975, 1.0, p))


class Overlay:
    """Elements drawn above everything (survive scene transitions), e.g. a running header."""

    def __init__(self, elements):
        self.elements = elements

    def draw(self, frame, t):
        for e in self.elements:
            draw_element(frame, e, t)
