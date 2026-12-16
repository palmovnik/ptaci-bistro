// POKUS: film stavby s realistickým vzhledem (stránka /pokus-realne/). Build: npm run build:realne
import { prehravac } from './film-ui.js';
import { realne } from './realne.js';
export const spust = (el, url, o = {}) => prehravac(el, url, { ...o, realne });
