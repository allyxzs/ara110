"""UI do ARA 110: preto, amarelo neon pontual, grade de cartões,
números grandes e playground de variáveis/funções com saída ao vivo
(simulado no servidor, sem eval)."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 110 · JavaScript Essencial</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#fafafa;min-height:100vh;
background:radial-gradient(820px 460px at 90% -10%,#facc1533,transparent),#050505}
header{max-width:1180px;margin:0 auto;padding:34px 22px 4px}
h1{margin:0;font-size:clamp(34px,5vw,56px);letter-spacing:-1px}
h1 .js{background:#facc15;color:#111;padding:0 14px;border-radius:14px}
.sub{color:#d4d4d8;max-width:660px;line-height:1.55}
nav{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}
nav a{color:#fef9c3;text-decoration:none;padding:8px 16px;border-radius:999px;
background:#ffffff10;border:1px solid #ffffff26}
nav a:hover{border-color:#facc15}
main{max-width:1180px;margin:0 auto;padding:8px 22px 44px;display:grid;gap:18px}
.numeros{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
@media(max-width:860px){.numeros{grid-template-columns:1fr 1fr}.palco{grid-template-columns:1fr!important}}
.numero{border-radius:22px;padding:20px;background:#ffffff0a;border:1px solid #ffffff1f}
.numero b{display:block;font-size:52px;line-height:1;color:#facc15}
.numero span{font-size:12px;color:#a3a3a3;text-transform:uppercase;letter-spacing:1px}
.palco{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.painel{border-radius:26px;padding:24px;background:#ffffff08;border:1px solid #ffffff1f}
label{display:block;margin:14px 0 6px;color:#fef9c3;font-size:14px}
input,select{width:100%;padding:11px 14px;border-radius:14px;border:1px solid #ffffff2b;
background:#111;color:#fafafa;font:inherit}
.dupla{display:grid;grid-template-columns:1fr 1fr;gap:12px}
button{margin-top:20px;background:#facc15;color:#111;border:0;border-radius:999px;
padding:13px 28px;font:inherit;font-weight:800;cursor:pointer}
button:hover{background:#fde047}
#console{background:#000;border:1px solid #facc1555;border-radius:18px;padding:18px;
font-family:ui-monospace,monospace;font-size:13.5px;line-height:1.75;min-height:270px;white-space:pre-wrap}
#console .saida{color:#fde047}
#previa{border:2px dashed #facc1566;border-radius:18px;padding:18px;margin-top:14px}
#titulo{margin:0;font-size:26px}
.pilula{display:inline-block;padding:4px 12px;border-radius:999px;background:#facc1526;color:#fef9c3;font-size:12px}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.mini{border-radius:22px;padding:18px;background:#ffffff08;border:1px solid #ffffff1c}
.mini .n{font-size:34px;font-weight:800;color:#facc15}
.mini h3{margin:6px 0}.mini p{color:#d4d4d8;font-size:14px;line-height:1.5}
footer{color:#a3a3a3;font-size:13px;text-align:center;padding:0 20px 30px}
</style></head><body>
<header>
<span class="pilula">ARA 110 · Fundamentos &amp; Aprendizado · 127.0.0.1:1100</span>
<h1><span class="js">JS</span> JavaScript Essencial</h1>
<p class="sub">Variáveis, funções e DOM para dar vida às páginas. Monte o
playground abaixo e execute: a simulação roda no servidor local, sem
eval e sem código arbitrário — seguro para experimentar.</p>
<nav><a href="#playground">Playground</a><a href="#trilha">Trilha</a><a href="/api/demo">API demo</a></nav>
</header>
<main>
<section class="numeros">
<div class="numero"><b>6</b><span>lições na trilha</span></div>
<div class="numero"><b>160</b><span>minutos no total</span></div>
<div class="numero"><b id="n-passos">0</b><span>passos executados</span></div>
<div class="numero"><b id="n-vars">0</b><span>variáveis vivas</span></div>
</section>
<section class="palco" id="playground">
<div class="painel">
<h2 style="margin-top:0">Playground</h2>
<div class="dupla">
<div><label for="nome">const nome =</label><input id="nome" value="Ana"></div>
<div><label for="idade">let idade =</label><input id="idade" type="number" value="17"></div>
</div>
<label for="operacao">Função <code>calcula(a, b)</code> faz</label>
<select id="operacao">
<option value="soma">soma — a + b</option>
<option value="multiplica">multiplica — a * b</option>
<option value="maior">maior — a &gt; b ? a : b</option>
<option value="concatena">concatena — junta textos</option>
</select>
<div class="dupla">
<div><label for="a">a (usa idade se vazio)</label><input id="a" type="number" placeholder="idade"></div>
<div><label for="b">b</label><input id="b" type="number" value="1"></div>
</div>
<button id="executar">▶ Executar passos</button>
<div id="previa"><span class="pilula">prévia do DOM · #titulo</span>
<h3 id="titulo">O título muda aqui</h3></div>
</div>
<div class="painel">
<h2 style="margin-top:0">Console</h2>
<div id="console">Clique em Executar para ver código e saída, passo a passo.</div>
</div>
</section>
<section id="trilha"><h2>Trilha de lições</h2><div class="grade" id="licoes"></div></section>
</main>
<footer>Local e privado: 127.0.0.1:1100, zero dependências, playground simulado sem eval.</footer>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function executar(){
 const a=$('a').value===''?{var:'idade'}:+$('a').value;
 const passos=[
  {tipo:'variavel',nome:'nome',valor:$('nome').value||'Ana',constante:true},
  {tipo:'variavel',nome:'idade',valor:+$('idade').value||0},
  {tipo:'funcao',nome:'calcula',parametros:['a','b'],operacao:$('operacao').value},
  {tipo:'chamada',funcao:'calcula',argumentos:[a,+$('b').value||0],guardar_em:'resultado'},
  {tipo:'console',modelo:'Olá, {nome}! O resultado foi {resultado}.'},
  {tipo:'dom',elemento:'#titulo',propriedade:'textContent',modelo:'Bem-vinda, {nome}! Resultado: {resultado}'},
 ];
 const r=await fetch('/api/executar',{method:'POST',headers:{'content-type':'application/json'},
  body:JSON.stringify({passos})});
 const d=await r.json();
 if(!d.ok){$('console').textContent='⚠️ '+d.erro;return;}
 $('console').innerHTML=d.resultado.trace.map(t=>
  esc(t.codigo)+'\n<span class="saida">  '+esc(t.saida)+'</span>').join('\n');
 $('n-passos').textContent=d.resultado.total_passos;
 $('n-vars').textContent=Object.keys(d.resultado.variaveis).length;
 const dom=d.resultado.dom['#titulo'];
 if(dom)$('titulo').textContent=dom.textContent;
}
$('executar').addEventListener('click',executar);
fetch('/api/demo').then(r=>r.json()).then(d=>{
 $('licoes').innerHTML=d.demo.licoes.map((l,i)=>
  '<article class="mini"><span class="n">'+(i+1)+'</span><h3>'+esc(l.titulo)+'</h3><p>'+
  esc(l.resumo)+'</p><span class="pilula">'+l.minutos+' min · '+esc(l.nivel)+'</span></article>').join('');
});
executar();
</script></body></html>
"""
