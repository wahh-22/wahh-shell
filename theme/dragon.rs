/// The dragon's outline: where each shape starts, and its curves (two control
/// points and the end). Written by wahh-shell's scripts/icons.py.
#[allow(clippy::type_complexity)]
const DRAGON: &[([f32; 2], &[[f32; 6]])] = &[
    (
        [485.0, 349.0],
        &[
            [640.0, 330.0, 800.0, 340.0, 934.0, 396.0],
            [930.0, 440.0, 945.0, 489.0, 985.0, 489.0],
            [1025.0, 489.0, 1058.0, 497.0, 1088.0, 510.0],
            [1088.0, 510.0, 1085.0, 490.0, 1085.0, 490.0],
            [1092.0, 506.0, 1100.0, 517.0, 1114.0, 523.0],
            [1114.0, 523.0, 1112.0, 503.0, 1112.0, 503.0],
            [1120.0, 520.0, 1128.0, 531.0, 1140.0, 537.0],
            [1140.0, 537.0, 1138.0, 517.0, 1138.0, 517.0],
            [1146.0, 535.0, 1155.0, 546.0, 1166.0, 550.0],
            [1166.0, 550.0, 1181.0, 548.0, 1181.0, 548.0],
            [1181.0, 548.0, 1203.0, 583.0, 1203.0, 583.0],
            [1203.0, 583.0, 1200.0, 587.0, 1200.0, 587.0],
            [1212.0, 598.0, 1225.0, 606.0, 1244.0, 606.0],
            [1244.0, 606.0, 1218.0, 626.0, 1218.0, 626.0],
            [1205.0, 612.0, 1195.0, 601.0, 1180.0, 594.0],
            [1165.0, 588.0, 1150.0, 582.0, 1152.0, 562.0],
            [1090.0, 533.0, 1050.0, 515.0, 1000.0, 514.0],
            [945.0, 514.0, 912.0, 550.0, 912.0, 600.0],
            [912.0, 655.0, 955.0, 699.0, 1025.0, 699.0],
            [1180.0, 699.0, 1302.0, 745.0, 1300.0, 872.0],
            [1290.0, 790.0, 1210.0, 735.0, 1132.0, 722.0],
            [1230.0, 755.0, 1270.0, 850.0, 1265.0, 967.0],
            [1258.0, 860.0, 1205.0, 770.0, 1150.0, 745.0],
            [1100.0, 722.0, 1050.0, 722.0, 1000.0, 720.0],
            [930.0, 717.0, 886.0, 665.0, 886.0, 606.0],
            [886.0, 555.0, 905.0, 525.0, 950.0, 498.0],
            [950.0, 498.0, 917.0, 406.0, 917.0, 406.0],
            [800.0, 365.0, 640.0, 345.0, 485.0, 349.0],
        ],
    ),
    (
        [457.0, 462.0],
        &[
            [600.0, 395.0, 760.0, 395.0, 913.0, 412.0],
            [913.0, 412.0, 917.0, 429.0, 917.0, 429.0],
            [760.0, 405.0, 620.0, 415.0, 457.0, 462.0],
        ],
    ),
    (
        [544.0, 566.0],
        &[
            [640.0, 490.0, 780.0, 440.0, 920.0, 438.0],
            [920.0, 438.0, 927.0, 456.0, 927.0, 456.0],
            [780.0, 458.0, 660.0, 505.0, 544.0, 566.0],
        ],
    ),
    (
        [1003.0, 442.0],
        &[
            [1080.0, 462.0, 1140.0, 500.0, 1179.0, 543.0],
            [1179.0, 543.0, 1168.0, 543.0, 1168.0, 543.0],
            [1130.0, 500.0, 1080.0, 465.0, 1003.0, 442.0],
        ],
    ),
];
/// How long each shape's outline is.
const DRAGON_LENGTHS: [f32; 4] = [3753.0, 947.3, 825.7, 412.9];
/// The corner and the height of the box around it, as `ROSE` leaves it.
const DRAGON_BOX: (f32, f32, f32) = (455.443, 336.443, 635.228);

/// The dragon in one smooth line, `height` px tall, its box's corner at `left`, `top`.
pub fn paint_dragon(window: &mut Window, left: f32, top: f32, height: f32, color: Hsla) {
    paint_dragon_drawn(window, left, top, height, color, 1.0);
}

/// [`paint_dragon`] with only the first `drawn` (0..1) of each shape's outline.
pub fn paint_dragon_drawn(
    window: &mut Window,
    left: f32,
    top: f32,
    height: f32,
    color: Hsla,
    drawn: f32,
) {
    if drawn <= 0.0 {
        return;
    }
    let (x0, y0, high) = DRAGON_BOX;
    let k = height / high;
    let at = |x: f32, y: f32| point(px(left + (x - x0) * k), px(top + (y - y0) * k));
    let width = px((6.5 * k).max(1.0));
    for ((start, curves), length) in DRAGON.iter().zip(DRAGON_LENGTHS) {
        let mut line = PathBuilder::stroke(width);
        if drawn < 1.0 {
            let length = length * k;
            line = line.dash_array(&[px(length * drawn), px(length * 2.0)]);
        }
        line.move_to(at(start[0], start[1]));
        for c in *curves {
            line.cubic_bezier_to(at(c[4], c[5]), at(c[0], c[1]), at(c[2], c[3]));
        }
        line.close();
        if let Ok(line) = line.build() {
            window.paint_path(line, color);
        }
    }
}

