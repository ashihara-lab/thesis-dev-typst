#import "../metadata.typ": thesis-info, binding-info
#import "../template/style.typ": thesis-style, title-page
#show: thesis-style.with(thesis-info)
#set page(
  width: binding-info.trim-width + 2 * binding-info.bleed,
  height: binding-info.trim-height + 2 * binding-info.bleed,
  margin: (
    left: 32mm + binding-info.bleed,
    right: 25mm + binding-info.bleed,
    top: 25mm + binding-info.bleed,
    bottom: 25mm + binding-info.bleed,
  ),
  numbering: none,
  header: none,
  footer: none,
)
#title-page(thesis-info)
