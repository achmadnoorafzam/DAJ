'use strict';
// Tulis helaian kiu audio (masa dialog, bunyi, suasana) dari garis masa filem: node src/cues.js work/cues.json
const fs = require('fs'), path = require('path'); require('./film'); const D = require('./direct'); const o = process.argv[2] || 'work/cues.json'; fs.mkdirSync(path.dirname(o), { recursive: true }); const c = D.cueSheet(); fs.writeFileSync(o, JSON.stringify(c)); console.log(`${c.dur.toFixed(2)} s, ${Math.ceil(c.dur * c.fps)} frames, ${c.shots.length} shots, ${c.lines.length} lines, ${c.sfx.length} sfx`);
