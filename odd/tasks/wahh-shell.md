# wahh-shell
Personal, self-updating build of gentle-shell-gpui: patches only, public repo.

## Specs
- S1: "tener temas animados personalizados" on the phone (Blue Glitch).
- S2: "quiero cambiar el icono de la app mobile y del escritorio".
- S6: "quiero esto de logo e imagen": the dragon, as icons and inside the app; "usa solo el negro de fondo o sin fondo, y azul para el dragon, que sea solo contorno, no uses mas colores".
- S7: a new session shows the dragon alone, "un poco mas grande, pero hacia arriba"; "que sea mas nitido" (smooth curves, no dots).
- S8: "cambiar esa parte que dice SEXY y dejar ahi solo el dragon en grande".
- S9: "los besos al escribir, quiero quitarlos y que salga letras como las que estan en el fondo animado".
- S10: "el icono porque no toma el estilo de los demas?": the Dock draws it in the system's icon style (the user's is dark, tinted blue).
- S11: "quitar esos botones": no red, yellow and green window buttons, and no gap where they were.
- S3: "cambiar el nombre": "que sea wahh-shell".
- S4: "que mi fork se actualice automaticamente cuando se actualice el original".
- S5: the installed official app is not replaced until the user has tried the new one.

## Tasks
- [x] T1 S1-S3: edits, icons, local build and isolated check (inline)
- [x] T2 S4: workflow, public repository, first release (inline)

## Log
- L1: "si, dale. que sea wahh-shell" (answer to the plan of a patches repository instead of a fork)
- L2: "[Image #1] quiero esto de logo e imagen" (Kali dragon wallpaper, blue neon on black)
- The first icons, a pixel W, were provisional.
- L3: "no me gusta ese dragon, parece que lo hiciste con la imagen original. replicalo que usa solo el negro de fondo o sin fondo, y azul para el dragon, que sea solo contorno, no uses mas colores."
- 16 and 32 px icons keep a filled shape: an outline has no room there.
- L4: "muestrame como seria el dragon solo?" then "si, un poco mas grande, pero hacia arriba"
- The user's banner.json hides the banner everywhere; wahh-shell ignores it for new sessions and never writes it.
- L5: "pero que sea mas nitido, el dragon se ve pixelado"
- Release v0.1.40 verified after download: checksums, signature, dragon icon, Blue Glitch with its scene.
- L6: "aun quiero hacer mas personalizaciones. quiero cambiar esa parte que dice SEXY y dejar ahi solo el dragon en grande. y los besos al escribir, quiero quitarlos y que salga letras como las que estan en el fondo animado."
- L7: "el icono porque no toma el estilo de los demas?" and "por que no se llama wahh-shell?" The second was the preview, run without its .app; the packaged app has the name.
- L8: "por ultimo es posible quitar esos botones? [Image #1]" (the window's traffic lights)
- L9: "de vez en cuando aparece aun los botones [Image #1]". Moving them off the window was not enough: macOS put them back after focus and size changes (reproduced, 3 of 30 captures). The native title bar is now hidden (0 of 60).
- L10: "crea un bot de gentle-shell-descktop que haga eso" (check for official releases, as GitHub had not fired the schedule once in 5.5 h). Bot "Actualizar wahh-shell", daily at 09:00, runs scripts/update.sh; tried once: CURRENT v0.1.40.
- L11: "aun no veo bots creados" (the app lists bots only when it connects) and "si no hay actualizacion que quede silencioso": the daily check closes its own session when there is nothing new. Tried with the exact daily text: closed in 5 s, no answer written.
- L12: "ahora que lo haga con deepseek": the `deepseek` profile is pinned to this clone (local, not committed). Seen answering: opencode-go/deepseek-v4.1-flash; the silent check too.
- L13: "en el telefono quiero mas letras en el fondo animado que en el escritorio [...] lo podemos poblar mucho mas": below 600 px wide the scene draws about 3 times as much (389 paint commands a frame on average, 120 before); the desktop is unchanged.
- L14: "cuando tengo el zfold cerrado si esta bien la cantidad de letras que hay, pero cuando lo abro se ven poquitas" (Fold7 open: 875 px wide, past the 600 px limit). The scene now knows the phone page by its document and grows with the area: closed 389 commands a frame as before, open 741 (was 120), desktop 120.
- L15: "como evitamos los de los permisos [...] quede listos siempre?" then "si, dale" to a certificate of its own: a separate job signs every version with it. The person makes it with scripts/certificate.sh, so its key never passes through an agent.
- 2026-12-28 22:12: the signed version installed (certificate leaf 694091545f48...), screen recording and accessibility granted and working. To confirm at the first real update: both still granted.
