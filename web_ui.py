"""
ChromaDB Web 浏览器 - 通过 HTTP API 连接已运行的 ChromaDB 服务
"""
import json
import os
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import chromadb

CHROMA_HOST = "127.0.0.1"
CHROMA_PORT = 8000
COLLECTION_NAME = "my_rag_docs"


def get_collection():
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    return client.get_collection(COLLECTION_NAME)


HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ChromaDB 浏览器</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f5f5f5; color: #333; }
  .header { background: #4f46e5; color: #fff; padding: 20px 30px; }
  .header h1 { font-size: 22px; }
  .header p { font-size: 13px; opacity: 0.8; margin-top: 4px; }
  .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
  .card { background: #fff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin-bottom: 16px; overflow: hidden; }
  .card-header { padding: 14px 20px; border-bottom: 1px solid #eee; font-weight: 600; font-size: 15px; }
  .card-body { padding: 20px; }
  .stats { display: flex; gap: 16px; flex-wrap: wrap; }
  .stat { flex: 1; min-width: 140px; text-align: center; padding: 16px; background: #f0f0ff; border-radius: 6px; }
  .stat-value { font-size: 28px; font-weight: 700; color: #4f46e5; }
  .stat-label { font-size: 12px; color: #666; margin-top: 4px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eee; }
  th { background: #fafafa; font-weight: 600; color: #555; position: sticky; top: 0; }
  tr:hover { background: #f8f8ff; }
  .preview { max-width: 400px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #555; }
  .meta { font-size: 11px; color: #999; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 10px; background: #e0e7ff; color: #4f46e5; font-size: 11px; margin: 1px; }
  .search-box { display: flex; gap: 10px; margin-bottom: 16px; }
  .search-box input { flex: 1; padding: 10px 14px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; outline: none; }
  .search-box input:focus { border-color: #4f46e5; }
  .search-box button { padding: 10px 24px; background: #4f46e5; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; }
  .search-box button:hover { background: #4338ca; }
  .sec-btn { background: #6b7280 !important; }
  .empty { text-align: center; padding: 40px; color: #999; }
  .error { background: #fee2e2; color: #dc2626; padding: 10px 14px; border-radius: 4px; margin: 10px 0; }
</style>
</head>
<body>
<div class="header">
  <h1>ChromaDB 浏览器</h1>
  <p>集合: my_rag_docs</p>
</div>
<div class="container">
  <div id="stats"></div>
  <div class="card">
    <div class="card-header">搜索文档</div>
    <div class="card-body">
      <div class="search-box">
        <input type="text" id="query" placeholder="输入搜索关键词..." onkeydown="if(event.key==='Enter') search()">
        <button onclick="search()">搜索</button>
        <button class="sec-btn" onclick="loadDocs()">全部文档</button>
      </div>
      <div id="results"></div>
    </div>
  </div>
</div>
<script>
async function api(path) {
  const r = await fetch(path);
  if (!r.ok) throw await r.text();
  return r.json();
}

async function loadStats() {
  try {
    const data = await api('/api/stats');
    document.getElementById('stats').innerHTML = '<div class="card"><div class="card-body"><div class="stats">' +
      '<div class="stat"><div class="stat-value">' + data.count + '</div><div class="stat-label">文档数</div></div>' +
      '<div class="stat"><div class="stat-value">' + data.dimension + '</div><div class="stat-label">向量维度</div></div>' +
      '</div></div></div>';
  } catch(e) {
    document.getElementById('stats').innerHTML = '<div class="error">连接失败: ' + e.message + '</div>';
  }
}

async function loadDocs() {
  const el = document.getElementById('results');
  el.innerHTML = '<div class="empty">加载中...</div>';
  try {
    const data = await api('/api/documents');
    renderDocs(data);
  } catch(e) {
    el.innerHTML = '<div class="error">' + e.message + '</div>';
  }
}

async function search() {
  const q = document.getElementById('query').value.trim();
  if (!q) return loadDocs();
  const el = document.getElementById('results');
  el.innerHTML = '<div class="empty">搜索中...</div>';
  try {
    const data = await api('/api/search?q=' + encodeURIComponent(q));
    renderDocs(data);
  } catch(e) {
    el.innerHTML = '<div class="error">' + e.message + '</div>';
  }
}

function renderDocs(docs) {
  const el = document.getElementById('results');
  if (!docs || docs.length === 0) {
    el.innerHTML = '<div class="empty">没有找到文档</div>';
    return;
  }
  let html = '<div style="overflow-x:auto"><table><thead><tr><th>#</th><th>内容</th><th>元数据</th><th>距离</th></tr></thead><tbody>';
  docs.forEach((d, i) => {
    let meta = '';
    if (d.metadata) {
      meta = Object.entries(d.metadata).map(([k,v]) => '<span class="badge">' + k + ': ' + v + '</span>').join(' ');
    }
    var sc = d.distance !== undefined ? (1 - d.distance).toFixed(4) : '-';
    html += '<tr><td>' + (i+1) + '</td><td><div class="preview" title="' + d.content.replace(/"/g,'&quot;') + '">' + d.content + '</div></td><td class="meta">' + meta + '</td><td>' + sc + '</td></tr>';
  });
  html += '</tbody></table></div>';
  el.innerHTML = html;
}
loadStats();
loadDocs();
</script>
</body>
</html>"""


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/':
            self._html(HTML)
            return

        try:
            if path == '/api/stats':
                col = get_collection()
                cnt = col.count()
                dim = 384
                self._json({'count': cnt, 'dimension': dim})

            elif path == '/api/documents':
                col = get_collection()
                result = col.get(limit=100)
                docs = []
                for i in range(len(result['ids'])):
                    docs.append({
                        'content': (result['documents'][i] or '')[:500],
                        'metadata': result['metadatas'][i] or {}
                    })
                self._json(docs)

            elif path == '/api/search':
                q = parse_qs(parsed.query).get('q', [''])[0]
                col = get_collection()
                result = col.query(query_texts=[q], n_results=20, include=['documents', 'metadatas', 'distances'])
                docs = []
                if result['documents'] and len(result['documents'][0]) > 0:
                    for i in range(len(result['documents'][0])):
                        docs.append({
                            'content': (result['documents'][0][i] or '')[:500],
                            'metadata': result['metadatas'][0][i] or {},
                            'distance': result['distances'][0][i] if result.get('distances') else 0
                        })
                self._json(docs)
            else:
                self.send_response(404)
                self.end_headers()
        except Exception as e:
            self._json({'error': str(e)}, 500)

    def _html(self, content):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))

    def _json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        pass


if __name__ == '__main__':
    port = 9000
    server = HTTPServer(('127.0.0.1', port), Handler)
    print(f"ChromaDB 浏览器已启动: http://127.0.0.1:{port}")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
