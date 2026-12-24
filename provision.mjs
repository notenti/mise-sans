// Create the Cloudflare Pages project and address for the Mise Sans page (the font's try-it page), once.
// Safe to run on every deploy: each step looks before it creates, and it never changes an address that is in use.
const { CLOUDFLARE_API_TOKEN: TOKEN, CLOUDFLARE_ACCOUNT_ID: ACCOUNT } = process.env;
const PROJECT = 'mise-sans';
const DOMAIN = 'mise.nateotenti.com';

async function cf(method, path, body) {
  const res = await fetch(`https://api.cloudflare.com/client/v4${path}`, {
    method,
    headers: { authorization: `Bearer ${TOKEN}`, 'content-type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok || json.success === false) {
    throw Object.assign(new Error(`${method} ${path}: ${res.status} ${JSON.stringify(json.errors || json).slice(0, 400)}`), { status: res.status });
  }
  return json.result;
}

const P = `/accounts/${ACCOUNT}/pages/projects`;
const project = await cf('GET', `${P}/${PROJECT}`).catch((e) => {
  if (e.status !== 404) throw e;
  return cf('POST', P, { name: PROJECT, production_branch: 'main' });
});

const zone = (await cf('GET', '/zones?name=nateotenti.com'))[0];
if (!zone) throw new Error('nateotenti.com is not on this Cloudflare account');
const records = await cf('GET', `/zones/${zone.id}/dns_records?name=${DOMAIN}`);
if (records.some((r) => r.type !== 'CNAME' || r.content !== project.subdomain)) throw new Error(`${DOMAIN} already points somewhere else; left it alone`);

const domains = await cf('GET', `${P}/${PROJECT}/domains`);
if (!domains.some((d) => d.name === DOMAIN)) await cf('POST', `${P}/${PROJECT}/domains`, { name: DOMAIN });
if (!records.length) await cf('POST', `/zones/${zone.id}/dns_records`, { type: 'CNAME', name: DOMAIN, content: project.subdomain, proxied: true, comment: 'Mise Sans page' });
console.log(`https://${DOMAIN} -> ${project.subdomain}`);
