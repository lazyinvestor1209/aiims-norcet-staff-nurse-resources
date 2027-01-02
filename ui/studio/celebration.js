import { animate } from 'motion/mini';

// Shared by the static exam readers as well as the React-enhanced home.
window.JustMockAICelebrate = (host, score, maximum) => {
  const result = score !== undefined;
  const ratio = result && maximum > 0 ? score / maximum : 0;
  if (result && !(ratio >= .5)) return;
  if (!host?.isConnected || !Element.prototype.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelector('.study-confetti.petals')?.remove();
  const layer = document.createElement('span');
  layer.className = 'study-confetti petals';
  layer.setAttribute('aria-hidden', 'true');
  host.append(layer);
  const daily = !result && host === document.body;
  const colors = daily ? ['#ffb640', '#8c68ef', '#10ad88'] : ['#b69aff', '#ff869f', '#f5b842', '#47caa5', '#76aef8'];
  const count = result ? (ratio >= .9 ? 90 : ratio >= .75 ? 64 : 38) : daily ? 72 : 18;
  const height = innerHeight;
  setTimeout(() => layer.remove(), 3600);
  for (let i = 0; i < count; i++) {
    const petal = document.createElement('span');
    petal.style.left = (i + .5) * 100 / count + '%';
    if (i % 3 === 0) petal.className = 'bloom';
    petal.style.background = colors[i % colors.length];
    layer.append(petal);
    const drift = daily ? Math.sin(i) * 115 : (i % 2 ? -1 : 1) * (20 + Math.random() * 56);
    animate(petal, {
      transform: ['translate(0,-36px) rotate(0deg)', 'translate('+drift+'px,'+height+'px) rotate('+drift*9+'deg)'],
      opacity: [1, 1, .95, 0]
    }, {duration: (count > 18 ? 2.2 : 1.35) + Math.random() * .6, delay: Math.random() * .6, ease:'linear'});
  }
};

// A visit lasts until the home is hidden or replaced. No durable dismissal flag.
let currentHome, notice, pending;
function syncGoal() {
  pending = null;
  const home = [...document.querySelectorAll('[data-goal-home]')].find(node =>
    Number(node.dataset.goalCount) >= 50 && node.parentElement?.getClientRects().length &&
    !node.closest('[hidden]') && !document.querySelector('dialog[open],body[data-mock-session=active]'));
  if (home === currentHome) return;
  notice?.remove();
  currentHome = home;
  if (!home) return;
  notice = document.createElement('aside');
  notice.className = 'goal-toast';
  const message = document.createElement('div');
  message.setAttribute('role', 'status');
  const title = document.createElement('strong');
  title.textContent = 'Congratulations! Daily goal complete';
  const detail = document.createElement('span');
  detail.textContent = home.dataset.goalHome + ' · ' + home.dataset.goalCount + ' of 50 questions today';
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = 'Keep it up!';
  button.onclick = () => notice.remove();
  message.append(title, detail);
  notice.append(message, button);
  document.body.append(notice);
  window.JustMockAICelebrate(document.body);
}
function scheduleGoal() {
  if (pending == null) pending = requestAnimationFrame(syncGoal);
}
const workspace = document.querySelector('#home,#exam-main');
if (workspace) {
  new MutationObserver(scheduleGoal).observe(workspace, {
    subtree: true, childList: true, attributeFilter: ['hidden', 'data-goal-count', 'open']
  });
  addEventListener('pageshow', () => { currentHome = undefined; scheduleGoal(); });
  scheduleGoal();
}
