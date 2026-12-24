from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json
src=Path('Campus-v2.html')
html=src.read_text(encoding='utf8')
assert "if(isBuilding)cover[n]=1;" in html
html=html.replace('if(isBuilding)cover[n]=1;', 'if(isBuilding)cover[n]=window.bid;').replace("paintMesh(p.find(mesh=>mesh.name.includes('非机动车停车棚')),true,0);","window.bid=1; const shed=p.find(mesh=>mesh.name.includes('非机动车停车棚'));paintMesh(shed,true,0);").replace("if(code!=='E1')paintMesh", "window.bid++;if(code!=='E1')paintMesh")
html=html.replace('const pixels=ctx.createImageData(width,height);',"""
const info=[null,...['车棚',...buildings.map(b=>b[0])].map(code=>{
 const m=code==='车棚'?shed:p.find(m=>m.name.includes('｜'+code+' ')),box=(m.geometry.computeBoundingBox(),m.geometry.boundingBox),{x,z}=box.getCenter(new H);
 return {code,name:m.name,x,z,min:box.min.y}
})];
canvas.width=width;canvas.height=height;
const im=ctx.createImageData(width,height);
gridY.forEach((v,i)=>{let n=v<0?0:1+Math.round(v*1000);im.data.set([n>>8,n&255,cover[i],255],4*i)});
ctx.putImageData(im,0,0);
window.result={info,url:canvas.toDataURL()};return;
const pixels=ctx.createImageData(width,height);""").replace("if(location.hash==='#terrain')Tt('terrainMain').click()", "draw(false)")
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 t=b.new_page()
 t.on('pageerror',lambda e:print(str(e)[:200]))
 tmp=Path('_terrain_preview.html'); tmp.write_text(html,encoding='utf8'); t.on('console',lambda m:print(m.text[:150]))
 t.goto(tmp.resolve().as_uri(),timeout=90000); tmp.unlink()
 t.wait_for_function('!!window.result',timeout=30000)
 data=t.evaluate('window.result')
 b.close()
data['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
print([(i['code'],round(i['min'],2)) for i in data['info'][1:]])
Path('terrain-data.js').write_text('const terrainData='+json.dumps(data,ensure_ascii=False),encoding='utf8')
