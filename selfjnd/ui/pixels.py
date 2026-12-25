"""Drawing on exact physical pixels.

Colors reach the screen unchanged only if images are neither scaled nor
smoothed, so stimuli are drawn without antialiasing in physical pixels.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter

def physical_size(widget):
    """Size of a widget in physical pixels."""
    ratio = widget.devicePixelRatioF()
    return round(widget.width() * ratio), round(widget.height() * ratio)

def draw_centered(painter, widget, image, center_y=0.5):
    """Draw an image, pixel for pixel, at the center of a top-level window."""
    width, height = physical_size(widget)
    x = (width - image.width()) // 2
    y = round(height * center_y) - image.height() // 2
    painter.save()
    painter.scale(1 / widget.devicePixelRatioF(), 1 / widget.devicePixelRatioF())
    painter.drawImage(x, y, image)
    painter.restore()

def plate_image(plate, pixels_per_degree):
    """Image of a plate. Every pixel has the exact code of a dot or a background."""
    size = round(plate.total_diameter * pixels_per_degree) + 2
    image = QImage(size, size, QImage.Format.Format_RGB32)
    image.fill(QColor(*plate.background_rgb))
    painter = QPainter(image)
    painter.setPen(Qt.PenStyle.NoPen)
    center = QPointF(size / 2, size / 2)

    def draw_disk(x, y, diameter, rgb):
        radius = diameter / 2 * pixels_per_degree
        position = center + QPointF(x, -y) * pixels_per_degree
        painter.setBrush(QColor(*rgb))
        painter.drawEllipse(QRectF(position.x() - radius, position.y() - radius,
                                   2 * radius, 2 * radius))

    draw_disk(0, 0, plate.total_diameter, plate.border_rgb)
    draw_disk(0, 0, plate.disk_diameter, plate.background_rgb)
    for (x, y), diameter, rgb in zip(
            plate.centers.tolist(), plate.diameters.tolist(), plate.rgb.tolist()):
        draw_disk(x, y, diameter, rgb)
    painter.end()
    return image

def striped_image(width, height, patch_size, stripe_rgb, patch_rgb):
    """One-pixel horizontal lines, black or stripe_rgb, around a flat patch."""
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor(0, 0, 0))
    painter = QPainter(image)
    for y in range(0, height, 2):
        painter.fillRect(0, y, width, 1, QColor(*stripe_rgb))
    painter.fillRect((width - patch_size) // 2, (height - patch_size) // 2,
                     patch_size, patch_size, QColor(*patch_rgb))
    painter.end()
    return image
