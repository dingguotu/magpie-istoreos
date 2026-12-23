module magpie-apkbuilder

go 1.27.0

require github.com/M0Rf30/pkgformat v0.4.4

require github.com/klauspost/compress v1.20.5 // indirect

replace github.com/M0Rf30/pkgformat => ../pkgformat

replace github.com/klauspost/compress => ../pkgformat/third_party/klauspost_compress
