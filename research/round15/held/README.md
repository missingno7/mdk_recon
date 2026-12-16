# Released 2026-12-16 (D48): draw_hud_ (00420830, 928 B)

Both patches are applied in src/. The text below is the state before D48.

`00420830_hud.patch` makes draw_hud_ exact. With it hud.c is complete, and the D39 order check then finds 412 unexplained bytes between
the _BSS of hud.c (ends 0057ea10) and of interbsp.c (0057ebac).

Those bytes are the globals of input.c, which lies between the two files in link order:

| Address | Record | Bytes | PS1 name |
|---|---|---:|---|
| 0057ea10 | live_joystick | 32 | joy |
| 0057ea30 | keys | 228 | keyinfo |
| 0057eb14 | mouse (registered as pointer_x) | 28 | mouse |
| 0057eb30 | keyinput | 124 | keyinput |

32 + 228 + 28 + 124 = 412. The PS1 symbols list the same four records, with the same sizes, in unit 36 (INPUT.CPP). Our source declares them
and defines them nowhere. `input_data.patch` defines them in input.c, in the original order.

It is held because input.c has an OBJECT_STRICT certificate, issued while its data was missing from our source. With the data its functions depend on an
object _BSS, which D32 never certifies, so the certificate has to be withdrawn. That needs a decision. The three functions of input.c stay STRICT.
