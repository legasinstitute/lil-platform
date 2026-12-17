<?php
// Usage: php tools/compile_theme.php <moodle-checkout> <theme-dir> <out.css>
// Compile the LIL theme SCSS the way Moodle does: pre + Boost default preset + extra.
$root = $argv[1]; $theme = $argv[2]; $out = $argv[3] ?? 'theme.css';
spl_autoload_register(function ($c) use ($root) {
    if (strpos($c, 'ScssPhp\\ScssPhp\\') === 0) {
        $f = "$root/public/lib/scssphp/src/" . str_replace('\\', '/', substr($c, 16)) . '.php';
        if (is_file($f)) { require $f; }
    }
});
$c = new ScssPhp\ScssPhp\Compiler();
$c->setImportPaths(["$root/public/theme/boost/scss"]);
$scss = file_get_contents("$theme/scss/pre.scss") . "\n"
      . file_get_contents("$root/public/theme/boost/scss/preset/default.scss") . "\n"
      . file_get_contents("$theme/scss/fonts.scss") . "\n"
      . file_get_contents("$theme/scss/post.scss");
$css = $c->compileString($scss)->getCss();
file_put_contents($out, $css);
foreach (['--bs-primary: #0E6B66', '--bs-primary: #4FB8AD', '--bs-body-bg: #FBF6EE', '--bs-body-bg: #0B1A18', 'font-family: "Fraunces"'] as $must) {
    if (strpos($css, $must) === false) { fwrite(STDERR, "missing in compiled CSS: $must\n"); exit(1); }
}
echo strlen($css), " bytes\n";
