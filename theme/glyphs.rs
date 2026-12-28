
/// Blue Glitch's glyphs: hex digits and half-width katakana.
fn glyph(n: usize) -> char {
    const HEX: &[u8] = b"0123456789ABCDEF";
    const KANA: usize = 0xFF9D - 0xFF66 + 1;
    let n = n % (HEX.len() + KANA);
    match HEX.get(n) {
        Some(digit) => *digit as char,
        None => char::from_u32((0xFF66 + n - HEX.len()) as u32).unwrap_or('0'),
    }
}

/// Paint typed glyph `i` centered on `center`, `tall` px, with the scene's
/// soft halo. `age` is its flight, 0..1: it changes a few times on the way.
pub fn paint_glyph(
    window: &mut Window,
    cx: &mut App,
    i: usize,
    age: f32,
    center: Point<Pixels>,
    tall: f32,
    color: Hsla,
) {
    for (reach, alpha) in [(1.5, 0.04), (1.1, 0.05), (0.75, 0.06)] {
        let side = px(tall * reach * 2.);
        let origin = point(center.x - side / 2., center.y - side / 2.);
        window.paint_quad(
            fill(Bounds::new(origin, size(side, side)), color.opacity(alpha)).corner_radii(side / 2.),
        );
    }
    let step = (age * 5.) as u32;
    let text = glyph((noise(i, 10 + step) * 997.) as usize).to_string();
    let run = TextRun {
        len: text.len(),
        font: font(crate::shared::ui::mono()),
        color,
        background_color: None,
        underline: None,
        strikethrough: None,
    };
    let line = window
        .text_system()
        .shape_line(text.into(), px(tall), &[run], None);
    let origin = point(center.x - line.width / 2., center.y - px(tall * 0.6));
    let _ = line.paint(origin, px(tall * 1.2), TextAlign::Left, None, window, cx);
}
