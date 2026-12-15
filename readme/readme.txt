Plugin "Exit on Last Tab".

Requires CudaText Beta 1.237+ with the change from issue #6457.

Behavior:
- Normal blank untitled last tab: exits immediately.
- Any real last document: CudaText closes it first.
- Modified document: native Save / Don't Save / Cancel flow.
- After a successful close, the plugin waits for CudaText's automatic
  replacement blank tab via on_tab_add and exits immediately from that tab.
- Cancel leaves the document and application open.
- No polling and no fixed post-close delay.

Authors:
  Andrey, https://github.com/avmaksimov
  Alexey Torgashin (CudaText)
License: MIT
