import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({plugins:[react()],server:{port:8570,strictPort:true,proxy:{'/api':'http://127.0.0.1:8571','/vecinal':{target:'http://127.0.0.1:8580',rewrite:path=>path.replace(/^\/vecinal/,'')||'/'}}},build:{rollupOptions:{output:{manualChunks:{react:['react','react-dom'],charts:['recharts']}}}}});
