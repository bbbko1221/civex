const fs = require('fs');
const content = fs.readFileSync('app/(app)/workflow/etape/[slug]/page.tsx', 'utf8');
const lines = content.split('\n');
lines.forEach((line, i) => {
  if (line.match(/^\s*"[a-z-]+":\s*\{/)) {
    console.log((i+1) + ': ' + line.trim());
  }
});
