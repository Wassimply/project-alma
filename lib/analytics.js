// Public Web Analytics site token from Cloudflare's HTML snippet. Never use an API key.
export const siteToken = '7c3a7dcdb6d14ad7ac84f83890cf54c3';

export function withAnalytics(html, token = siteToken) {
  if (!token) return html;
  if (!/^[0-9a-f]{32}$/i.test(token)) throw new Error('Invalid Cloudflare Web Analytics site token');
  const beacon = `<script>
if (location.origin === 'https://wassimply.github.io' && location.pathname.startsWith('/project-alma/')) {
  const beacon = document.createElement('script');
  beacon.type = 'module';
  beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  beacon.dataset.cfBeacon = '{"token":"${token}"}';
  document.head.appendChild(beacon);
}
</script>`;
  return html
    .replace("connect-src 'none';", "connect-src https://cloudflareinsights.com/cdn-cgi/rum;")
    .replace("script-src 'unsafe-inline';", "script-src 'unsafe-inline' https://static.cloudflareinsights.com/beacon.min.js;")
    .replace(/<\/(body|html)>/i, (end) => beacon + end);
}
