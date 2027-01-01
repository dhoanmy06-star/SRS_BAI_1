"""Gui yeu cau thang tu trinh duyet, dung khi giao dien khong cho bam nut."""


def send(driver, url, data=None, method="POST"):
    """Tra ve {status, path, body} sau khi trinh duyet di theo chuyen huong."""
    return driver.execute_async_script("""
        const [url, data, method, done] = arguments;
        const t = document.querySelector('[name=_token]') || document.querySelector('meta[name=csrf-token]');
        const b = new URLSearchParams(data || {});
        b.set('_token', t ? (t.value || t.content) : '');
        if (method !== 'POST') b.set('_method', method);
        fetch(url, {method: 'POST', body: b, credentials: 'same-origin'})
          .then(async r => done({status: r.status, path: new URL(r.url).pathname, body: await r.text()}))
          .catch(e => done({status: 0, path: '', body: String(e)}));""", url, data or {}, method)
