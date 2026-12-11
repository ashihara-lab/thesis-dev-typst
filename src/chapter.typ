// Compatibility entry point for older chapter-build scripts.
// Each chapter now owns its standalone preview and exports chapter-body.
#let chapter-path = sys.inputs.at("chapter")
#include chapter-path
