import sys, re
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'Expected {count} x {old[:80]!r}, found {n}')
    s = s.replace(old, new)

def cut(start, end, new=''):
    """Replace from `start` up to and including `end` (both unique)."""
    global s
    assert s.count(start) == 1, f'start not unique: {start[:60]!r}'
    i = s.index(start)
    j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

# ---------------------------------------------------------------- meta
rep('pour chiens et chats. Spatule d’étalage offerte." />',
    'pour chiens et chats. Deux tailles, huit coloris, livraison offerte en France." />')
rep('On y choisit un coloris pastel, la quantité, on découvre les bienfaits, des idées de recettes, des avis et une FAQ, puis on remplit un panier latéral avec offre duo et commande simulée.',
    'On y choisit un coloris, une taille et la quantité, on découvre les bienfaits, des idées de recettes et une FAQ, puis on remplit un panier latéral avec offre duo.')

# ---------------------------------------------------------------- prices, shipping, sizes
rep('u3=1990,d3=2990,Y=490,f3=3500,p3=490,m3=10,h3=`licksy-cart-v1`,',
    'u3=2990,d3=0,Y=490,f3=0,p3=0,m3=10,h3=`licksy-cart-v2`,'
    'SZ=[{id:`grand`,name:`Grand`,dims:`20 × 20 cm`,price:2990,al:[`large`,`l`,`grande`]},'
    '{id:`petit`,name:`Petit`,dims:`15,5 × 15,5 cm`,price:2490,al:[`small`,`s`,`petite`]}],'
    'kc=(e,t)=>`${e}:${t}`,'
    'kz=e=>SZ.find(t=>t.id===String(e).split(`:`)[1])??SZ[0],')

# ---------------------------------------------------------------- 8 real colours (ids kept where possible)
rep('b3=[{id:`rose`,name:`Rose pastel`,hex:`#F4A7B9`},{id:`jaune`,name:`Jaune solaire`,hex:`#F7C948`},{id:`menthe`,name:`Vert menthe`,hex:`#8FD3B6`},{id:`ciel`,name:`Bleu ciel`,hex:`#8ECAE6`},{id:`taupe`,name:`Gris taupe`,hex:`#B5A89F`}]',
    'b3=[{id:`abricot`,name:`Abricot`,hex:`#E8B98F`,al:[`apricot`]},'
    '{id:`noir`,name:`Noir`,hex:`#3D3739`,al:[`black`]},'
    '{id:`ciel`,name:`Bleu`,hex:`#7FAFDB`,al:[`blue`]},'
    '{id:`grisfonce`,name:`Gris foncé`,hex:`#6B6F75`,al:[`gris fonces`,`dark gray`,`dark grey`]},'
    '{id:`menthe`,name:`Vert`,hex:`#8CC7A5`,al:[`green`]},'
    '{id:`taupe`,name:`Gris clair`,hex:`#C7CBCF`,al:[`gris clairs`,`light gray`,`light grey`]},'
    '{id:`rose`,name:`Rose`,hex:`#F4A7B9`,al:[`pink`]},'
    '{id:`jaune`,name:`Jaune`,hex:`#F7C948`,al:[`yellow`]}]')
cut('x3={rose:{recto:null', 'taupe:{recto:null,verso:null,spatule:null}}', 'x3={}')
rep(',{id:`spatule`,label:`Spatule`}', '')
rep('d6=e=>b3.find(t=>t.id===e)??b3[0]', 'd6=e=>b3.find(t=>t.id===String(e).split(`:`)[0])??b3[0]')

# ---------------------------------------------------------------- Shopify variant mapping (colour + size)
rep('function ab(e){let t=ib(e);return b3.find(e=>ib(e.name)===t||e.id===t)??b3.find(e=>t.split(/[\\s-]+/)[0]===e.id||t.startsWith(ib(e.name).split(` `)[0]))}',
    'function ab(e){let t=ib(e);return b3.find(e=>ib(e.name)===t||e.id===t||e.al.includes(t))}'
    'function az(e){let t=ib(e);return SZ.find(e=>ib(e.name)===t||e.id===t||e.al.includes(t))}')
rep('function ob(e){let t={};for(let n of e.variants.nodes){let e=null;for(let t of n.selectedOptions)if(e=ab(t.value))break;e&&!t[e.id]&&(t[e.id]={id:n.id,available:n.availableForSale,price:u6(n.price),compareAt:u6(n.compareAtPrice),image:n.image?.url??null})}return t}',
    'function ob(e){let t={};for(let n of e.variants.nodes){let e=null,r=null;for(let t of n.selectedOptions)e||=ab(t.value),r||=az(t.value);if(!e||!r)continue;let i=kc(e.id,r.id);t[i]||(t[i]={id:n.id,available:n.availableForSale,price:u6(n.price),compareAt:u6(n.compareAtPrice),image:n.image?.url??null})}return t}')
rep('d=b3.filter(e=>!c[e.id]).map(e=>e.name)',
    'd=b3.flatMap(e=>SZ.filter(t=>!c[kc(e.id,t.id)]).map(t=>`${e.name} ${t.name}`))')
rep('lb=x.createContext({live:!1,status:`demo`,price:u3,compareAt:d3,soldOut:new Set,images:{}})',
    'lb=x.createContext({live:!1,status:`demo`,price:u3,compareAt:d3,pr:e=>kz(e).price,ca:()=>d3,soldOut:new Set,images:{}})')
cut('b=b3.map(e=>a[e.id]).find(Boolean);return{ctx:', 'checkout:y}',
    'b=null;return{ctx:x.useMemo(()=>{let e=e=>a[e]?.price??kz(e).price;return{live:_3,status:r,price:e(kc(b3[0].id,SZ[0].id)),compareAt:d3,pr:e,ca:e=>a[e]?a[e].compareAt??0:d3,'
    'soldOut:r===`ready`?new Set(b3.flatMap(e=>SZ.map(t=>kc(e.id,t.id))).filter(e=>!a[e]?.available)):new Set,'
    'images:g3.useVariantImages?Object.fromEntries(Object.entries(a).map(([e,t])=>[e,t.image])):{}}},[r,a]),remote:s,checkout:y}')

# ---------------------------------------------------------------- cart persistence + totals
rep('for(let n of b3){let r=Number(e?.[n.id]);Number.isInteger(r)&&r>0&&(t[n.id]=Math.min(m3,r))}',
    'for(let n of b3)for(let i of SZ){let a=kc(n.id,i.id),r=Number(e?.[a]);Number.isInteger(r)&&r>0&&(t[a]=Math.min(m3,r))}')
rep('function v6(e,t=u3,n=null){let r=Object.values(e).reduce((e,t)=>e+t,0),i=r*t,',
    'function v6(e,t=u3,n=null){let r=Object.values(e).reduce((e,t)=>e+t,0),i=Object.entries(e).reduce((n,[r,i])=>n+i*(typeof t==`function`?t(r):t),0),')
rep('v6(n,C.ctx.price,C.remote),[n,C.ctx.price,C.remote]', 'v6(n,C.ctx.pr,C.remote),[n,C.ctx.pr,C.remote]')

# ---------------------------------------------------------------- App: size state
rep('let[e,t]=x.useState(`rose`),', 'let[e,t]=x.useState(`rose`),[$Z,$W]=x.useState(`grand`),')
rep('B.jsx(C8,{colorId:e,setColorId:t,onAdd:ie,ctaRef:_})', 'B.jsx(C8,{colorId:e,setColorId:t,size:$Z,setSize:$W,onAdd:ie,ctaRef:_})')
rep('B.jsx(hx,{visible:f&&!i&&!m,colorId:e,onAdd:ie})', 'B.jsx(hx,{visible:f&&!i&&!m,colorId:kc(e,$Z),onAdd:ie})')
rep('function C8({colorId:e,setColorId:t,onAdd:n,ctaRef:r}){', 'function C8({colorId:e,setColorId:t,size:$z,setSize:$w,onAdd:n,ctaRef:r}){')
rep('B.jsx(S8,{colorId:e,setColorId:t,onAdd:n,ctaRef:r})', 'B.jsx(S8,{colorId:e,setColorId:t,size:$z,setSize:$w,onAdd:n,ctaRef:r})')

# ---------------------------------------------------------------- product panel (S8)
rep('function S8({colorId:e,setColorId:t,onAdd:n,ctaRef:r}){let{price:i,compareAt:a,soldOut:o}=ub(),s=o.has(e),',
    'function S8({colorId:e,setColorId:t,size:$z,setSize:$w,onAdd:n,ctaRef:r}){let{pr:$p,ca:$c,soldOut:o}=ub(),$k=kc(e,$z),i=$p($k),a=$c($k),s=o.has($k),')
rep('onClick:()=>{s||(n(e,l,p.current),', 'onClick:()=>{s||(n($k,l,p.current),')
# fake rating link under the title
cut('B.jsx(l8,{delay:.14,className:`mt-5`,children:B.jsxs(`a`,{href:`#avis`', 'avis vérifiés`]})]})}),')
rep('children:`TVA incluse · spatule d’étalage offerte`', 'children:`Livraison offerte en France`')
rep('children:B.jsx(x8,{value:e,onChange:t})})',
    'children:B.jsx(x8,{value:e,onChange:t,size:$z})}),'
    'B.jsx(l8,{delay:.27,className:`mt-6`,children:B.jsx(Zs,{value:$z,onChange:$w,color:e})})')
rep('Z(`· 2 tapis pour ${Q(l6(2,i))}, livraison offerte`)', 'Z(`· −${Q(Y)} sur le 2e tapis`)')
rep('[[s3,`Expédition sous 48 h`],[S4,`Paiement sécurisé`],[v4,`Retour sous 30 jours`]]',
    '[[s3,`Livraison offerte`],[S4,`Paiement sécurisé`],[v4,`Retour sous 14 jours`]]')

# colour picker: sold-out per colour+size
rep('function x8({value:e,onChange:t}){let{soldOut:n}=ub(),',
    'function x8({value:e,onChange:t,size:$z}){let{soldOut:$n}=ub(),n={has:e=>$n.has(kc(e,$z))},')

# size picker, same visual language as the colour swatches
SIZE_PICKER = (
 'function Zs({value:e,onChange:t,color:n}){let{pr:r,soldOut:i}=ub(),c=kz(`:`+e);'
 'return B.jsxs(`div`,{children:['
  'B.jsxs(`p`,{className:`flex items-baseline gap-2 text-[15px]`,id:`taille-label`,children:['
   'B.jsx(`span`,{className:`font-semibold`,children:`Taille`}),'
   'B.jsx(`span`,{className:`text-[#2A1A22]`,children:Z(`${c.name} · ${c.dims}`)})]}),'
  'B.jsx(`div`,{role:`radiogroup`,"aria-labelledby":`taille-label`,className:`mt-3 grid grid-cols-2 gap-2`,'
   'children:SZ.map(a=>{let o=a.id===e,s=i.has(kc(n,a.id));'
   'return B.jsxs(`button`,{type:`button`,role:`radio`,"aria-checked":o,"aria-label":s?`${a.name} (épuisé)`:`${a.name}, ${a.dims}`,onClick:()=>t(a.id),'
    'className:`press-sm relative flex flex-col items-start rounded-2xl bg-white px-4 py-3 text-left`,children:['
     'o?B.jsx(H.span,{layoutId:`size-ring`,className:`absolute inset-0 rounded-2xl border-2 border-[#2A1A22]`,transition:{type:`spring`,duration:.45,bounce:.28}})'
      ':B.jsx(`span`,{"aria-hidden":!0,className:`absolute inset-0 rounded-2xl border border-[rgba(42,26,34,0.16)]`}),'
     'B.jsxs(`span`,{className:`relative flex w-full items-baseline justify-between gap-2`,children:['
      'B.jsx(`span`,{className:`text-[15px] font-semibold`,children:a.name}),'
      'B.jsx(`span`,{className:`text-[15px] font-semibold tnum`,children:Q(r(kc(n,a.id)))})]}),'
     'B.jsx(`span`,{className:X(`relative text-[13px]`,s?`text-[#B0233F]`:`text-[#64505A]`),children:Z(s?`${a.dims} · épuisé`:a.dims)})]},a.id)})})]})}'
)
rep('function S8({colorId:e,setColorId:t,size', SIZE_PICKER + 'function S8({colorId:e,setColorId:t,size')

# ---------------------------------------------------------------- sticky add-to-cart bar
rep('function hx({visible:e,colorId:t,onAdd:n}){let{price:r,compareAt:i,soldOut:a}=ub(),',
    'function hx({visible:e,colorId:t,onAdd:n}){let{pr:$p,ca:$c,soldOut:a}=ub(),r=$p(t),i=$c(t),')
rep('children:[`Tapis Licksy · `,s.name]', 'children:[`Tapis Licksy · `,s.name,` · `,kz(t).name]')

# ---------------------------------------------------------------- cart line + upsell
rep('function _x({id:e,qty:t,onQty:n,onRemove:r}){let{price:i}=ub(),', 'function _x({id:e,qty:t,onQty:n,onRemove:r}){let{pr:$p}=ub(),i=$p(e),')
rep('[a.name,` · spatule incluse`]', '[a.name,` · `,kz(e).name,` · `,Z(kz(e).dims)]')
rep('function vx({cart:e,onAdd:t}){let{price:n,soldOut:r}=ub(),i=b3.filter(e=>!r.has(e.id)),a=(i.find(t=>!e[t.id])??i[0]??b3[0]).id,[o,s]=x.useState(a),c=d6(r.has(o)?a:o),l=n-Y;',
    'function vx({cart:e,onAdd:t}){let{pr:$p,soldOut:r}=ub(),$z=kz(Object.keys(e)[0]??``).id,i=b3.filter(e=>!r.has(kc(e.id,$z))),a=(i.find(t=>!e[kc(t.id,$z)])??i[0]??b3[0]).id,[o,s]=x.useState(a),c=d6(r.has(kc(o,$z))?a:o),n=$p(kc(c.id,$z)),l=n-Y;')
rep('t(c.id,1)', 't(kc(c.id,$z),1)')
rep('Z(`2 tapis pour ${Q(l6(2,n))} au lieu de ${Q(2*n)}, et la livraison devient offerte.`)',
    'Z(`Taille ${kz(`:`+$z).name.toLowerCase()} : 2 tapis pour ${Q(l6(2,n))} au lieu de ${Q(2*n)}. La remise s’applique automatiquement au paiement.`)')

# ---------------------------------------------------------------- spatula
cut(',B.jsx(H.div,{initial:{opacity:0},animate:{opacity:1},transition:{duration:.5,delay:.45}', 'children:`Spatule d’étalage offerte`})',
    ',B.jsx(H.div,{initial:{opacity:0},animate:{opacity:1},transition:{duration:.5,delay:.45},className:`absolute -right-1 -top-2 grid size-[92px] rotate-[9deg] place-items-center rounded-full bg-[#CF2F4E] p-3 text-center text-[12px] font-bold leading-[1.15] text-white shadow-[0_10px_24px_-10px_rgba(207,47,78,0.8)] sm:-right-3 sm:size-[104px] sm:text-[13px]`,children:`Livraison offerte`})')
rep('var m8=[`Livraison offerte dès 35 € d’achat`,`Spatule d’étalage incluse avec chaque tapis`]',
    'var m8=[`Livraison offerte en France`,`Offre duo : −4,90 € sur le 2e tapis`]')
rep('{title:`Étalez avec la spatule Licksy`,body:`Une fine couche suffit : yaourt, purée ou pâtée, lissée jusque dans les reliefs du bout de la spatule offerte.`',
    '{title:`Garnissez le tapis`,body:`Une fine couche suffit : yaourt, purée ou pâtée, lissée jusque dans les reliefs du dos d’une cuillère.`')
rep('`Étalez à la spatule dans les alvéoles', '`Étalez à la cuillère dans les alvéoles')
rep('à étaler en deux coups de spatule.', 'à étaler en deux coups de cuillère.')
rep('`Cinq coloris, quatre textures, une spatule offerte.`', '`Huit coloris, deux tailles, quatre textures.`')
rep('[`Inclus`,`Spatule d’étalage`]', '[`Contenu`,`1 tapis de léchage`]')
rep('[`Dimensions`,`20 × 20 cm`]', '[`Tailles`,`Grand 20 × 20 cm · Petit 15,5 × 15,5 cm`]')

# ---------------------------------------------------------------- unverified "sans BPA"
rep('children:`Silicone alimentaire · 100 % sans BPA`', 'children:`Silicone de qualité alimentaire`')
rep('[`Matière`,`Silicone alimentaire, sans BPA`]', '[`Matière`,`Silicone de qualité alimentaire`]')
rep('Le silicone alimentaire 100 % sans BPA ne garde', 'Le silicone de qualité alimentaire ne garde')
rep('[n4,`Sans BPA`,`silicone alimentaire`]', '[n4,`Silicone`,`qualité alimentaire`]')

# ---------------------------------------------------------------- FAQ: sizes, delivery, returns
rep('Le tapis Licksy mesure 20 × 20 cm pour environ 1 cm d’épaisseur. Assez grand pour un berger, assez fin pour une langue de chat : ses quatre zones offrent une belle surface sans encombrer le sol ni le rebord de la baignoire.',
    'Le tapis Licksy existe en deux tailles : Grand, 20 × 20 cm, et Petit, 15,5 × 15,5 cm. Le grand offre plus de surface aux chiens moyens et grands ; le petit convient bien aux chats et aux petits chiens.')
rep('Votre commande est expédiée sous 48 h ouvrées, puis livrée en 2 à 4 jours ouvrés. La livraison est offerte dès 35 € d’achat, et toujours avec l’offre duo ; en dessous, elle coûte 4,90 €. Vous recevez un numéro de suivi dès l’expédition.',
    'Votre commande est préparée puis expédiée par notre entrepôt partenaire. Comptez en général 4 à 10 jours ouvrés de livraison en France. La livraison est offerte, sans minimum d’achat, et vous recevez un numéro de suivi dès l’expédition.')
rep('Vous disposez de 30 jours après réception pour nous le retourner. Écrivez-nous à bonjour@licksy.fr : nous vous indiquons la marche à suivre sous 24 h ouvrées.',
    'Vous disposez de 14 jours après réception pour exercer votre droit de rétractation. Écrivez-nous à contact.licksy@gmail.com : nous vous indiquons la marche à suivre.')
rep('Notre équipe répond sous 24 h ouvrées, avec de vrais conseils de propriétaires.', 'Écrivez-nous : nous vous répondons par e-mail dans les meilleurs délais.')
rep('bonjour@licksy.fr', 'contact.licksy@gmail.com', 7)
rep('` Paiement sécurisé · CB, Visa, Mastercard, PayPal, Apple Pay`', '` Paiement sécurisé par Shopify`')

# ---------------------------------------------------------------- fake reviews removed
rep('{id:`avis`,label:`Avis`},', '')
rep('B.jsx(dx,{}),', '')
rep(',[`Avis clients`,`#avis`]', '')


# ---------------------------------------------------------------- newsletter hidden until it really works
# Set NL to !0 once a real e-mail service is connected.
rep('u3=2990,d3=0,', 'NL=!1,SOC={Instagram:``,TikTok:``,Pinterest:``},u3=2990,d3=0,')
rep('children:[B.jsx(`h2`,{className:`font-display text-balance text-[clamp(1.9rem,1.4rem+1.6vw,2.75rem)] leading-[1.06]`,children:`Une recette de saison par mois. Rien de plus.`}),B.jsxs(`form`,{onSubmit:s,',
    'children:[NL&&B.jsx(`h2`,{className:`font-display text-balance text-[clamp(1.9rem,1.4rem+1.6vw,2.75rem)] leading-[1.06]`,children:`Une recette de saison par mois. Rien de plus.`}),NL&&B.jsxs(`form`,{onSubmit:s,')

# ---------------------------------------------------------------- social links: inactive until a real URL is set in SOC
rep('children:B.jsxs(`a`,{href:`#`,className:`group inline-flex items-center gap-1 transition-colors hover:text-white`,children:[e,B.jsx(l2,{className:`size-4 opacity-60 transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5`,"aria-hidden":!0})]})},e))',
    'children:SOC[e]?B.jsxs(`a`,{href:SOC[e],target:`_blank`,rel:`noopener`,className:`group inline-flex items-center gap-1 transition-colors hover:text-white`,children:[e,B.jsx(l2,{className:`size-4 opacity-60 transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5`,"aria-hidden":!0})]}):B.jsxs(`span`,{className:`inline-flex items-center gap-1 text-[#C7B3BB]`,children:[e,B.jsx(`span`,{className:`opacity-60`,children:`· bientôt`})]})},e))')


# ---------------------------------------------------------------- narrow phones / large text: let size buttons and duo box wrap
rep('className:`press-sm relative flex flex-col items-start rounded-2xl bg-white px-4 py-3 text-left`',
    'className:`press-sm relative flex flex-col items-start rounded-2xl bg-white px-3.5 py-3 text-left`')
rep('B.jsxs(`span`,{className:`relative flex w-full items-baseline justify-between gap-2`,children:[B.jsx(`span`,{className:`text-[15px] font-semibold`,children:a.name}),B.jsx(`span`,{className:`text-[15px] font-semibold tnum`,',
    'B.jsxs(`span`,{className:`relative flex w-full flex-wrap items-baseline justify-between gap-x-2`,children:[B.jsx(`span`,{className:`text-[15px] font-semibold`,children:a.name}),B.jsx(`span`,{className:`whitespace-nowrap text-[15px] font-semibold tnum`,')
rep('className:`press flex w-full items-center justify-between gap-4 rounded-2xl border border-dashed',
    'className:`press flex w-full flex-wrap items-center justify-between gap-x-3 gap-y-2 rounded-2xl border border-dashed')
rep('B.jsx(`span`,{className:`shrink-0 font-semibold underline underline-offset-4`,children:l>=2?`Duo sélectionné`:`Composer mon duo`})',
    'B.jsx(`span`,{style:{marginLeft:`2rem`},className:`shrink-0 whitespace-nowrap font-semibold underline underline-offset-4`,children:l>=2?`Duo sélectionné`:`Composer mon duo`})')


# ---------------------------------------------------------------- cart title: keep "(n tapis)" on one line
rep('B.jsxs(`span`,{className:`font-body text-[15px] font-medium text-[#64505A] tnum`,children:[`(`,r.qty,` tapis)`]})',
    'B.jsxs(`span`,{className:`font-body whitespace-nowrap text-[15px] font-medium text-[#64505A] tnum`,children:[`(`,r.qty,` tapis)`]})')


# ---------------------------------------------------------------- cart on narrow screens: wrap "Retirer", keep space before close button
rep('B.jsxs(`div`,{className:`mt-auto flex items-center justify-between gap-2 pt-3`,children:[B.jsx(p8,{value:t,onChange:t=>n(e,t),size:`sm`',
    'B.jsxs(`div`,{className:`mt-auto flex flex-wrap items-center justify-between gap-x-2 gap-y-1 pt-3`,children:[B.jsx(p8,{value:t,onChange:t=>n(e,t),size:`sm`')
rep('B.jsxs(`div`,{className:`flex items-center justify-between px-5 pb-4 pt-5 sm:px-6`,children:[B.jsxs(`h2`,{id:`cart-title`',
    'B.jsxs(`div`,{className:`flex items-center justify-between gap-3 px-5 pb-4 pt-5 sm:px-6`,children:[B.jsxs(`h2`,{id:`cart-title`')


# ---------------------------------------------------------------- Shopify option values like "Grand (20 × 20 cm)": ignore the bracketed part when matching
rep('var ib=e=>String(e).normalize(`NFD`).replace(/[\\u0300-\\u036f]/g,``).toLowerCase().trim();',
    'var ib=e=>String(e).normalize(`NFD`).replace(/[\\u0300-\\u036f]/g,``).replace(/\\(.*?\\)/g,``).replace(/\\s+/g,` `).toLowerCase().trim();')

open(dst, 'w', encoding='utf-8').write(s)
print('OK', len(s))
