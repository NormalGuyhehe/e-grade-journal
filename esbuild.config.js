const esbuild = require('esbuild');
const fs = require('fs');
const path = require('path');

const isWatch = process.argv.includes('--watch');

// Копируем HTML и CSS в dist
function copyAssets() {
    if (!fs.existsSync('dist')) fs.mkdirSync('dist');
    fs.copyFileSync('src/index.html', 'dist/index.html');
    fs.copyFileSync('src/styles/main.css', 'dist/main.css');
    console.log('[assets] HTML & CSS copied to dist/');
}

copyAssets();

const buildOptions = {
    entryPoints: ['src/ts/main.ts'],
    bundle: true,
    outfile: 'dist/bundle.js',
    sourcemap: true,
    target: 'es2022',
    format: 'iife', // Важно для pywebview! IIFE работает без модульной системы браузера
    logLevel: 'info',
};

if (isWatch) {
    esbuild.context(buildOptions).then(ctx => {
        ctx.watch();
        console.log('[esbuild] Watching for changes...');
    });
} else {
    esbuild.build(buildOptions).then(() => {
        console.log('[esbuild] Build complete.');
    });
}