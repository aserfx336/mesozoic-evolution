const { parseGlb } = require('./glb');
const f = process.argv[2] || 'assets/glb/Trex.glb';
const g = parseGlb(f);
const j = g.json;
console.log('file', f);
console.log('nodes', j.nodes.length, 'meshes', (j.meshes || []).length, 'skins', (j.skins || []).length, 'anims', (j.animations || []).length);
console.log('bones(skin joints)', j.skins[0].joints.length);
console.log('bone names:', j.skins[0].joints.map(i => `${i}:${j.nodes[i].name}`).join(' '));
console.log('\nanimations:');
(j.animations || []).forEach((a, i) => {
  const dur = Math.max(...a.samplers.map(s => {
    const acc = j.accessors[s.input];
    return acc.max ? acc.max[0] : 0;
  }));
  console.log(' ', i, a.name, 'dur', dur.toFixed(3), 'channels', a.channels.length);
});
// 打印 bone 局部位移，判断骨长
console.log('\nlocal translation per joint:');
for (const ji of j.skins[0].joints) {
  const n = j.nodes[ji];
  console.log('  ', n.name.padEnd(24), (n.translation || [0, 0, 0]).map(v => v.toFixed(3)).join(', '),
    'children:', (n.children || []).map(c => j.nodes[c].name).join(','));
}
