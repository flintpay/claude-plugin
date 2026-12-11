#!/usr/bin/env node
// Fails when a skill points Claude at a file that is not in the plugin, e.g. a docs page renamed by a docs sync.
// Checks every backticked relative path (`../...`) in skills/*/SKILL.md, resolved from the skill's folder.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';

const root = resolve(dirname(new URL(import.meta.url).pathname), '..');
let broken = 0;
let checked = 0;
for (const skill of readdirSync(join(root, 'skills'))) {
  const file = join(root, 'skills', skill, 'SKILL.md');
  if (!existsSync(file)) continue;
  readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
    for (const [, path] of line.matchAll(/`(\.\.\/[^`\s]+)`/g)) {
      checked++;
      if (!existsSync(resolve(dirname(file), path))) {
        console.log(`skills/${skill}/SKILL.md:${i + 1}: missing ${path}`);
        broken++;
      }
    }
  });
}
console.log(`${checked} paths checked, ${broken} missing`);
process.exit(broken ? 1 : 0);
