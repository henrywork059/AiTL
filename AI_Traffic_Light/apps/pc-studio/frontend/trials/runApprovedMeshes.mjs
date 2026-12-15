import {registerHooks} from 'node:module';
registerHooks({resolve(specifier,context,next){if(specifier==='./pedestrianHU01')return next(specifier+'.ts',context);return next(specifier,context);}});
await import('./approvedMeshes.test.mjs');
