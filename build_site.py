import json
import os
import re
import unicodedata

MONTH_NAMES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}

def slugify(text):
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8').lower()
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text

def build_all():
    with open('seeds.json', 'r', encoding='utf-8') as f:
        seeds = json.load(f)

    # 1. Generate plantas/*.md
    os.makedirs('plantas', exist_ok=True)
    for s in seeds:
        slug = slugify(s['name'])
        md_path = os.path.join('plantas', f'{slug}.md')
        months_str = ', '.join([MONTH_NAMES.get(m, str(m)) for m in s.get('planting_months', [])])
        
        md_content = f"""# {s['name']}

![{s['name']}](../{s['image_path']})

### 📋 Ficha Técnica de Cultivo

* 🌿 **Familia Botánica:** {s.get('family', 'Varias')}
* 🌱 **Germinación:** {s.get('germination_days', '-')} días (~{s.get('germination_temp', '-')})
* 🕒 **Tiempo hasta la cosecha:** ~{s.get('harvest_days', '-')} días
* 📦 **Stock disponible:** {s.get('stock', '-')} semillas / unidades
* 📅 **Meses de siembra:** {months_str}
* ⚠️ **Método de siembra / Maceta:** {s.get('removal_type', '-')}

---

### 📝 Observaciones y Tips
> {s.get('observations', 'Sin observaciones')}

[⬅ Volver al listado en HuertAlerta](https://github.com/dilelu94/HuertAlerta)
"""
        with open(md_path, 'w', encoding='utf-8') as f_out:
            f_out.write(md_content)

    print(f'Generated {len(seeds)} markdown cards in plantas/')

    # 2. Generate index.html
    cards_html = []
    for s in seeds:
        months_str = ', '.join([MONTH_NAMES.get(m, str(m)) for m in s.get('planting_months', [])])
        months_json = json.dumps(s.get('planting_months', []))
        
        card = f"""    <div class="card" id="p{s['id']}" data-months='{months_json}'>
      <h2>{s['name']} <span class="tag">{s.get('family', 'Huerta')}</span></h2>
      <img src="{s['image_path']}" alt="{s['name']}">
      <ul>
        <li>🌱 <strong>Germinación:</strong> {s.get('germination_days', '-')} días (~{s.get('germination_temp', '-')})</li>
        <li>🕒 <strong>Tiempo a la cosecha:</strong> ~{s.get('harvest_days', '-')} días</li>
        <li>📦 <strong>Stock:</strong> {s.get('stock', '-')} semillas / unidades</li>
        <li>📅 <strong>Meses de siembra:</strong> {months_str}</li>
        <li>⚠️ <strong>Siembra / Maceta:</strong> {s.get('removal_type', '-')}</li>
      </ul>
      <blockquote>📝 <strong>Tips de cultivo:</strong> {s.get('observations', '')}</blockquote>
    </div>"""
        cards_html.append(card)

    cards_joined = '\n\n'.join(cards_html)

    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HuertAlerta - Fichas de Cultivo</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #f0f4f1; color: #2d3748; margin: 0; padding: 16px; }}
    .container {{ max-width: 680px; margin: 0 auto; }}
    header {{ text-align: center; margin-bottom: 20px; }}
    h1 {{ color: #2e7d32; margin-bottom: 6px; }}
    p.sub {{ color: #666; margin-top: 0; font-size: 0.95em; }}
    .filter-bar {{ display: flex; justify-content: center; gap: 8px; margin-bottom: 20px; }}
    .filter-btn {{ background: #e2e8f0; border: none; padding: 8px 16px; border-radius: 20px; font-weight: 600; cursor: pointer; color: #4a5568; transition: all 0.2s; }}
    .filter-btn.active {{ background: #2e7d32; color: white; }}
    .card {{ background: white; border-radius: 14px; padding: 20px; margin-bottom: 24px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); scroll-margin-top: 20px; border: 1px solid #e2e8f0; }}
    .card h2 {{ margin-top: 0; color: #1b5e20; display: flex; justify-content: space-between; align-items: center; font-size: 1.25em; }}
    .card img {{ width: 100%; border-radius: 10px; max-height: 420px; object-fit: cover; display: block; margin: 14px 0; background: #e8ede9; }}
    .tag {{ background: #e8f5e9; color: #2e7d32; padding: 4px 10px; border-radius: 20px; font-size: 0.65em; font-weight: 600; text-transform: uppercase; }}
    ul {{ list-style: none; padding: 0; margin: 12px 0; }}
    li {{ padding: 6px 0; border-bottom: 1px solid #f0f2f5; font-size: 0.95em; }}
    li:last-child {{ border-bottom: none; }}
    blockquote {{ background: #f1f8e9; border-left: 4px solid #4caf50; margin: 14px 0 0 0; padding: 12px 14px; border-radius: 0 8px 8px 0; font-size: 0.92em; color: #33691e; }}
  </style>
  <script>
    function filterCards(type) {{
      const currentMonth = new Date().getMonth() + 1;
      const cards = document.querySelectorAll('.card');
      const buttons = document.querySelectorAll('.filter-btn');
      buttons.forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');

      cards.forEach(card => {{
        if (type === 'all') {{
          card.style.display = 'block';
        }} else if (type === 'season') {{
          const months = JSON.parse(card.getAttribute('data-months') || '[]');
          card.style.display = months.includes(currentMonth) ? 'block' : 'none';
        }}
      }});
    }}
  </script>
</head>
<body>
  <div class="container">
    <header>
      <h1>🌱 HuertAlerta</h1>
      <p class="sub">Catálogo visual de cultivo e inventario familiar</p>
      <div class="filter-bar">
        <button class="filter-btn active" onclick="filterCards('all')">Ver Todas ({len(seeds)})</button>
        <button class="filter-btn" onclick="filterCards('season')">Solo de Temporada</button>
      </div>
    </header>

{cards_joined}

  </div>
</body>
</html>
"""
    with open('index.html', 'w', encoding='utf-8') as f_out:
        f_out.write(html_content)

    print(f'Generated index.html with {len(seeds)} plant cards.')

if __name__ == '__main__':
    build_all()
