"""What the video says and does. Each beat: the caption, how to say it if that differs, and steps as (seconds into the beat, step)."""
S = lambda name, *a, **k: (lambda f: getattr(f, name)(*a, **k))
BOWLS = '<svg viewBox="0 0 40 20" width="230"><path d="M2 3h16l-3 14H5z" fill="#0c5a45"/><path d="M22 3h16l-3 14H25z" fill="#f0b429"/></svg>'
SPLIT = '<h2>Every visitor is put in a group at random</h2><div class="three">' + ''.join(f'<div class="g{i}"><b>{n}</b><p>{t}</p></div>' for i, (n, t) in enumerate([('3 in 5', 'see the match'), ('1 in 5', 'sees only the sponsor’s name'), ('1 in 5', 'sees no sponsor')])) + '</div>'
RANK = '<h2>In each top fifth, how many waited over 100 days</h2><div class="bars">' + ''.join(f'<div class="r{i}"><span>{t}</span><i style="width:{n * 15}px"></i><b>{n} in 100</b></div>' for i, (t, n) in enumerate([('Picked by chance', 28), ('Oldest first', 40), ('Our model', 55)])) + '</div><p class="note">Tested on rescuers the model never saw.</p>'
STUDIES = '<h2>Published experiments disagree</h2><div class="three two"><div class="g0"><h3>A match helps</h3><p>50,083 letters to past donors in the US. Karlan and List, 2007</p></div><div class="g1"><h3>Naming the donor works better</h3><p>25,000 letters to opera-goers in Germany. Huck, Rasul and Shephard, 2013</p></div></div>'
COST = '<h2>For every 1,000 visitors</h2><div class="three"><div class="g0"><b>RM0</b><p>hosting and model cost</p></div><div class="g1"><b>RM200</b><p>in gifts</p></div><div class="g2"><b>RM120</b><p>in matches</p></div></div><p class="note g1">If 2 in 100 visitors give RM10 to a pet that can be matched. The 2 is an assumption, not a measurement.</p>'
FAILED = '<h2>Tested, failed, left out</h2><ul><li class="g0">Guessing which donors a match would persuade</li><li class="g1">Holding rescuers whose givers support only them: it caught half of the honest ones</li></ul>'
END = f'{BOWLS}<h1>Double Bowl</h1><h3>A match that proves itself</h3><p class="note">Pet photos and listing facts: PetFinder.my. Donor experiment: Karlan and List (2007), CC BY 4.0.<br>Computer voice: Ming 3.0. Payments, bills, clinics and the sponsor are simulated.</p>'
FORM, OUT = '#give form', '#out'

BEATS = [
 dict(text='This is Seidi, a dog in Selangor, Malaysia.', say='This is Saydee, a dog in Selahngor, Malaysia.', do=[
   (0, S('open', 'index.html')), (0, S('click', '[data-arm=match]')), (0, S('jump', sc=0, x=370, y=235, z=1.6)), (0, S('scroll', '#give', 0, 40)), (.04, S('to', 3.2, x=520, y=290, z=1.15))]),
 dict(text='About 54 in 100 pets with a listing like this wait more than 100 days for a home.', do=[(0, S('cam', '#give form > p', 1.9, 1.3))]),
 dict(text='Until then, someone has to pay the vet.', do=[(0, S('cam', '#give .bar', 1.9, .9))]),
 dict(text='A brand could double every small gift. But how would it know the match changed anything?', do=[(0, S('wide', 1.6))], gap=.6),
 dict(text='Double Bowl is a match that proves itself.', do=[(0, S('card', f'{BOWLS}<h1>Double Bowl</h1><h3>A match that proves itself</h3>'))], gap=.7),
 dict(text='You pick a gift, and the sponsor’s bowl fills to the same level.', do=[
   (0, S('nocard')), (0, S('cam', '#give .bowls', 1.7, 1.0)), (.5, S('move', '#give input[value="20"] + span', .6)), (1.2, S('click', '#give input[value="20"]')), (2.2, S('move', '#give input[value="10"] + span', .5)), (2.8, S('click', '#give input[value="10"]'))]),
 dict(text='Ten ringgit becomes twenty. It goes to the clinic’s bill, never to anyone as cash.', do=[
   (0, S('move', '#give .btn', .5)), (.7, S('click', '#give .btn')), (.75, S('cam', '#pay', 1.06, .9))]),
 dict(text='E-wallets come first. On Billplz, online banking costs a flat RM1.25: an eighth of this gift.', say='E-wallets come first. On Bill Pleaz, online banking costs a flat one ringgit twenty-five: an eighth of this gift.', do=[
   (.3, S('move', '#pay .pick label span', .7)), (3.6, S('move', '#pay .btn', .6)), (4.4, S('click', '#pay .btn'))]),
 dict(text='The giving page works in Malay too.', do=[
   (0, S('click', '#pay .btn')), (0, S('jump', sc=0)), (0, S('wide', .6)), (0, S('move', '[lang=ms], .lang', .5)), (.6, S('click', '[lang=ms], .lang'))], gap=1.2),
 dict(text='Rescuers describe a pet and see its chance of a long wait as they type.', do=[
   (0, S('js', 'localStorage.removeItem("double-bowl-lang")')), (0, S('open', 'rescuer.html')), (0, S('scroll', '.cols', 0, 30)), (.1, S('cam', '.cols', 1.08, 1.2)), (.4, S('move', '[name=Age]', .7)), (1.3, S('set', '[name=Age]', '12')), (2.1, S('set', '[name=Age]', '6')), (2.9, S('set', '[name=Age]', '2'))]),
 dict(text='The model learned from 14,993 PetFinder.my listings, and it runs on the rescuer’s own phone.', say='The model learned from fourteen thousand, nine hundred and ninety-three Pet Finder listings, and it runs on the rescuer’s own phone.', do=[
   (.2, S('cam', '#out .bar', 1.4, 1.2)), (1.6, S('set', '[name=Age]', '30'))]),
 dict(text='Of the pets it ranks highest, 55 in 100 really did wait that long. Ranking by age finds 40.', do=[
   (0, S('card', RANK)), (.05, S('to', .3, cur=0)), (.3, S('on', '.r0')), (.9, S('on', '.r1')), (1.6, S('on', '.r2'))], gap=.8),
 dict(text='Does matching even help? One big experiment said yes. Another said just naming the donor works better.', do=[(0, S('card', STUDIES, 0)), (1.5, S('on', '.g0')), (3.7, S('on', '.g1'))], gap=.8),
 dict(text='So we test it every month. Every visitor is put in a group at random.', do=[(0, S('card', SPLIT, 0))]),
 dict(text='Three in five see the match. One in five sees only the sponsor’s name. One in five sees no sponsor.', do=[
   (0, S('on', '.g0')), (1.9, S('on', '.g1')), (4.3, S('on', '.g2'))], gap=.7),
 dict(text='The report can then estimate how many gifts the match really caused.', do=[
   (0, S('open', 'sponsor.html')), (0, S('scroll', '.cols', 0, 25)), (0, S('nocard'))]),
 dict(text='In this test month the match works, and the report says keep matching.', do=[
   (0, S('move', '#f .btn', .7)), (.9, S('click', '#f .btn')), (1.4, S('cam', '#out h2', 1.5, 1.0))], gap=1.3),
 dict(text='In this one the match does nothing, and the report says: we can’t tell yet.', do=[
   (0, S('wide', .6)), (.1, S('move', '#f input[value="0,0"] + span', .6)), (.8, S('click', '#f input[value="0,0"]')), (1.1, S('move', '#f .btn', .5)), (1.7, S('click', '#f .btn')), (2.2, S('cam', '#out h2', 1.5, 1.0))], gap=1.2),
 dict(text='Try to catch it lying. Run a thousand months in which the match does nothing.', do=[
   (0, S('wide', .8)), (0, S('scroll', '#stress', 1.0, 190)), (1.2, S('move', '#stress', .8)), (3.4, S('click', '#stress'))]),
 dict(text='A report that trusts published research claims success almost every time. Ours, about 4 times in 100.', do=[
   (.1, S('cam', '#so', 1.5, 1.2))], gap=1.0),
 dict(text='Guessing which donors a match would persuade failed our test, so it is not in the product.', do=[
   (0, S('card', FAILED)), (.05, S('to', .3, cur=0)), (.2, S('on', '.g0')), (3.6, S('on', '.g1'))], gap=.8),
 dict(text='Everything runs in the visitor’s browser, so hosting and the model cost nothing.', do=[(0, S('card', COST, 0)), (1.0, S('on', '.g0'))]),
 dict(text='If 2 in 100 visitors give RM10, a thousand visitors raise RM320 for vet bills.', say='If two in a hundred visitors give ten ringgit, a thousand visitors raise three hundred and twenty for vet bills.', do=[
   (.2, S('on', '.g1')), (2.6, S('on', '.g2'))], gap=1.0),
 dict(text='Payments, bills and the sponsor are simulated here. The pets, the model and the maths are real.', do=[
   (0, S('open', 'index.html')), (0, S('scroll', '#pets', 0, 40)), (0, S('nocard')), (.1, S('to', 6.5, sc=1500))]),
 dict(text='Next: one clinic, one sponsor, and one month with real givers.', do=[(0, S('card', END))], gap=3.0),
]

STAGE = '''<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{font-family:Schibsted;src:url(/fonts/schibsted-var.woff2);font-weight:400 900}
*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;overflow:hidden;background:#fff;font:400 40px/1.35 Schibsted;color:#17211d}
#view{position:absolute;inset:0 0 120px;overflow:hidden}#world{position:absolute;width:1280px;height:640px;transform-origin:0 0}iframe{width:1280px;height:640px;border:0;display:block}
#cur{position:absolute;left:0;top:0;width:46px}#ring{position:absolute;width:70px;height:70px;margin:-35px;border-radius:50%;border:5px solid #f0b429}
#cap{position:absolute;inset:960px 0 0;background:#17211d;color:#fff;display:grid;place-items:center;text-align:center;font-size:37px;font-weight:550;line-height:1.25;padding:0 90px}#cap span{text-wrap:balance}
#card{position:absolute;inset:0;background:#f1f5f2;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding:0 150px;gap:34px}
h2,h3,.note,p,li{text-wrap:balance}h1{font-size:150px;line-height:1;letter-spacing:-.03em;font-weight:780}h2{font-size:64px;letter-spacing:-.02em;line-height:1.1;font-weight:740}h3{font-size:58px;font-weight:550;color:#0c5a45}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:50px;width:100%;margin-top:30px}.three b{font-size:130px;letter-spacing:-.03em;line-height:1.05;color:#0c5a45}.three p{font-size:44px}
.two{grid-template-columns:1fr 1fr}.two h3{margin-bottom:16px}
.note{font-size:34px;color:#55625c;max-width:1500px}li{font-size:50px;margin:0 0 26px}ul{padding-left:44px}
.bars{display:grid;gap:34px;margin-top:20px}.bars div{display:flex;align-items:center;gap:30px;font-size:46px}.bars span{width:390px}.bars i{height:78px;background:#a9b8b0;border-radius:0 8px 8px 0}.bars .r2 i{background:#0c5a45}
[class^=g],.note[class*=g],[class^=r]{opacity:.12}#card .on{opacity:1}
</style><div id="view"><div id="world"><iframe name="app"></iframe></div><div id="ring"></div><svg id="cur" viewBox="0 0 24 24"><path d="M4 2l15 12.5-7.2.6L8.200 22z" fill="#17211d" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg><div id="card"></div></div><div id="cap"><span></span></div>
<script>const q = s => document.querySelector(s); function draw(v) {
  const k = 1.5 * v.z, W = 1920, H = 960, tx = Math.min(0, Math.max(W - 1280 * k, W / 2 - v.x * k)), ty = Math.min(0, Math.max(H - 640 * k, H / 2 - v.y * k));
  q('#world').style.transform = `translate(${tx}px,${ty}px) scale(${k})`; try { q('iframe').contentWindow.scrollTo(0, v.sc); } catch {}
  q('#cur').style.cssText = `transform:translate(${tx + v.cx * k}px,${ty + v.cy * k}px);opacity:${v.cur}`; q('#ring').style.cssText = `transform:translate(${tx + v.cx * k}px,${ty + v.cy * k}px) scale(${.4 + v.ring});opacity:${(1 - v.ring) * v.cur}`;
  q('#card').style.opacity = v.card; }</script>'''
