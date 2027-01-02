import { animate } from 'motion/mini';

// Shared by the static exam readers as well as the React-enhanced home.
window.JustMockAICelebrate = (host, score, maximum) => {
  const result = score !== undefined;
  if (result && !(maximum > 0 && score / maximum >= .8)) return;
  if (!host?.isConnected || !Element.prototype.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelector('.study-confetti.petals')?.remove();
  const layer = document.createElement('span');
  layer.className = 'study-confetti petals';
  layer.setAttribute('aria-hidden', 'true');
  host.append(layer);
  const colors = ['#b69aff', '#ff869f', '#f5b842', '#47caa5', '#76aef8'];
  const count = result ? 32 : 18;
  const height = innerHeight;
  setTimeout(() => layer.remove(), 2400);
  for (let i = 0; i < count; i++) {
    const petal = document.createElement('span');
    petal.style.left = (i + .5) * 100 / count + '%';
    petal.style.background = colors[i % colors.length];
    layer.append(petal);
    const drift = (i % 2 ? -1 : 1) * (20 + Math.random() * 56);
    animate(petal, {
      transform: ['translate(0,-24px) rotate(0deg)', 'translate('+drift+'px,'+height+'px) rotate('+drift*9+'deg)'],
      opacity: [1, 1, 0]
    }, {duration: (result ? 1.6 : 1.1) + Math.random() * .4, delay: Math.random() * .3, ease:'easeOut'});
  }
};
