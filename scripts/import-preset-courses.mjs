// 将 preset-courses/ 中的 15 门预置课程导入本地 OpenMAIC（需先启动服务）
// 用法：node scripts/import-preset-courses.mjs
import fs from 'node:fs';
import path from 'node:path';

const BASE = process.env.OPENMAIC_URL || 'http://127.0.0.1:3000';
const dir = path.resolve(process.cwd(), 'preset-courses');
const files = fs.readdirSync(dir).filter((f) => f.endsWith('.json') && f !== 'manifest.json');
let ok = 0;
for (const file of files) {
  const doc = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
  const stageId = doc.stage?.id || path.basename(file, '.json');
  const res = await fetch(`${BASE}/api/persistence/documents/${stageId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(doc),
  });
  if (!res.ok) {
    console.error(`FAIL ${stageId}: HTTP ${res.status} ${await res.text()}`);
    process.exitCode = 1;
    continue;
  }
  ok++;
  console.log(`imported ${stageId}: ${doc.stage?.name ?? ''}`);
}
console.log(`done: ${ok}/${files.length} courses imported`);
