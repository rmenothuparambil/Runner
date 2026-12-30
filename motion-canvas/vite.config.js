import {defineConfig} from 'vite';
import motionCanvas from '@motion-canvas/vite-plugin';
const plugin = typeof motionCanvas === 'function' ? motionCanvas : motionCanvas.default;
export default defineConfig({plugins: plugin({project:'./src/project.js'})});