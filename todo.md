# To Do

## Stories: solve the design problems before the first full deck

The `stories/` folder will hold one Reveal.js deck per story. Resume bullets will link to slides in these decks. Solve these problems before building a full deck:

- **Ken Burns on background images.** Slides use `data-background-image`, so Reveal.js draws the image itself and there is no `<img>` to style. Put the zoom and pan values on the `<section>` as data attributes. Shared JavaScript copies them onto the background element. It restarts the animation each time the slide appears.
- **Reading mode.** Fragments pace a talk one point at a time, but a reader who follows a link needs each press to go to the next slide with all bullets showing. Turn Reveal's `fragments` setting off when the link asks for reading mode. Keep presenting mode as the default.
- **Link checker.** Write a script that collects every slide `id`. It checks that every link between decks points at an `id` that exists. It checks every link from the resume the same way. It also checks that every image a slide uses is in the shared pool.
