const bytes = Uint8Array.from(atob("PACKED"), c => c.charCodeAt(0));
export default {
  fetch(request) {
    const url = new URL(request.url);
    if (url.hostname === 'www.openagcp.org' || url.protocol !== 'https:') {
      url.hostname = 'openagcp.org';
      url.protocol = 'https:';
      return Response.redirect(url.href, 301);
    }
    if (url.pathname !== '/') return new Response('Not found', {status:404});
    if (!['GET','HEAD'].includes(request.method)) return new Response(null,{status:405});
    const content = new Response(bytes).body.pipeThrough(new DecompressionStream('gzip'));
    return new Response(request.method === 'HEAD' ? null : content, {headers:{
      'Content-Type':'text/html; charset=utf-8',
      'Cache-Control':'public, max-age=300',
      'Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; frame-ancestors 'none'",
      'X-Content-Type-Options':'nosniff'
    }});
  }
};
