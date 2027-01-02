import {build} from 'esbuild';
await build({entryPoints:['src.jsx'],bundle:true,minify:true,format:'iife',platform:'browser',target:['es2020'],jsx:'automatic',define:{'process.env.NODE_ENV':'"production"'},outfile:'../../website/studio.js',legalComments:'linked'});
await build({entryPoints:['celebration.js'],bundle:true,minify:true,format:'iife',platform:'browser',target:['es2020'],outfile:'../../website/celebration.js',legalComments:'inline'});
