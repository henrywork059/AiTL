import {defineConfig} from "vite";
import react from "@vitejs/plugin-react";
import {resolve} from "node:path";
export default defineConfig({plugins:[react()],build:{outDir:"dist-fe05-trial",emptyOutDir:true,rollupOptions:{input:resolve(process.cwd(),"analyticsTrial.html")}}});
