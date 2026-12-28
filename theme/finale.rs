//! The entrance after Continue: the dragon alone, large, drawing its own
//! outline; the screen then dissolves into the app. Paint and layout only; it
//! takes no input.

use std::time::Duration;

use gpui_kit::*;

use crate::shared::banner::{BannerConfig, paint_dragon_drawn, rose};
use crate::shared::ui;

/// From Continue to the app.
pub(super) const FINALE: Duration = Duration::from_millis(3600);
/// The dissolve starts this far in (0..1).
pub(super) const DISSOLVE: f32 = 0.82;
/// The outline is whole this far in (0..1).
const DRAWN: f32 = 0.55;
/// The most of the window the dragon takes, in height and in width.
const TALL: f32 = 0.62;
const WIDE: f32 = 0.7;

/// The whole entrance. What the banner shows doesn't matter here.
pub(super) fn render(_: BannerConfig) -> impl IntoElement {
    div()
        .size_full()
        .with_animation("finale-dragon", Animation::new(FINALE), |el, t| {
            let t = (t / DRAWN).clamp(0., 1.);
            let reveal = t * t * (3. - 2. * t);
            el.child(
                canvas(
                    |_, _, _| {},
                    move |bounds, _, window, cx| {
                        let (_, (cols, rows)) = rose();
                        let ratio = cols as f32 / rows as f32;
                        let (w, h) = (f32::from(bounds.size.width), f32::from(bounds.size.height));
                        let height = (h * TALL).min(w * WIDE / ratio);
                        let center = bounds.center();
                        paint_dragon_drawn(
                            window,
                            f32::from(center.x) - height * ratio / 2.,
                            f32::from(center.y) - height / 2.,
                            height,
                            ui::petal(),
                            if cx.reduce_motion() { 1. } else { reveal },
                        );
                    },
                )
                .size_full(),
            )
        })
}
