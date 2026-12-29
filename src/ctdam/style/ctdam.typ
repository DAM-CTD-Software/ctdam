// The ctdam look for typst documents: reports and docs figures.
// Reads colours, fonts and sizes from style.toml next to this file.
//
// Usage:
//   #import "/src/ctdam/style/ctdam.typ": *
//   #show: ctdam-style.with(mode: "light")
//   #text(fill: colors.light.parameter.temperature)[Temperature]
//
// typst needs the DejaVu fonts of matplotlib, see docs/figures/build.py.

#let style = toml("style.toml")

// Turns the "#rrggbb" strings of a style.toml table into typst colours.
#let to-colors(table) = {
  let result = (:)
  for (key, value) in table {
    if type(value) == dictionary {
      result.insert(key, to-colors(value))
    } else {
      result.insert(key, rgb(value))
    }
  }
  result
}

#let colors = (light: to-colors(style.light), dark: to-colors(style.dark))

// Font sizes and line widths as typst lengths, e.g. sizes.label or lines.thin
#let sizes = (
  body: style.size.body * 1pt,
  label: style.size.label * 1pt,
  small: style.size.small * 1pt,
  title: style.size.title * 1pt,
)
#let lines = (data: style.line.data * 1pt, thin: style.line.thin * 1pt)

// Page, text and code settings for a whole document.
#let ctdam-style(mode: "light", body) = {
  let c = colors.at(mode)
  set page(fill: c.background)
  set text(font: style.font.sans, size: sizes.body, fill: c.text)
  show raw: set text(font: style.font.mono)
  body
}
