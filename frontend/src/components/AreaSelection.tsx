import React from 'react';
import { Box } from '@mui/material';

interface AreaSelectionProps {
  onAreaSelected: (area: { x: number, y: number, width: number, height: number }) => void;
}

interface Area {
  startX: number;
  startY: number;
  width: number;
  height: number;
}

const AreaSelection: React.FC<AreaSelectionProps> = ({ onAreaSelected }) => {
  const [isSelecting, setIsSelecting] = React.useState(false);
  const [area, setArea] = React.useState<Area | null>(null);
  const [startPoint, setStartPoint] = React.useState<{ x: number, y: number } | null>(null);

  const handleMouseDown = (e: React.MouseEvent) => {
    const { offsetX, offsetY } = e.nativeEvent;
    setIsSelecting(true);
    setStartPoint({ x: offsetX, y: offsetY });
    setArea({
      startX: offsetX,
      startY: offsetY,
      width: 0,
      height: 0
    });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isSelecting || !startPoint || !area) return;

    const { offsetX, offsetY } = e.nativeEvent;
    const width = offsetX - startPoint.x;
    const height = offsetY - startPoint.y;

    setArea({
      startX: width > 0 ? startPoint.x : offsetX,
      startY: height > 0 ? startPoint.y : offsetY,
      width: Math.abs(width),
      height: Math.abs(height)
    });
  };

  const handleMouseUp = () => {
    setIsSelecting(false);
    if (area) {
      const element = document.getElementById('area-selection-container');
      if (element) {
        const { width: containerWidth, height: containerHeight } = element.getBoundingClientRect();
        onAreaSelected({
          x: (area.startX / containerWidth) * 100,
          y: (area.startY / containerHeight) * 100,
          width: (area.width / containerWidth) * 100,
          height: (area.height / containerHeight) * 100
        });
      }
    }
    setArea(null);
  };

  return (
    <Box
      id="area-selection-container"
      sx={{
        position: 'relative',
        width: '100%',
        height: '100%',
        cursor: 'crosshair'
      }}
      onMouseDown={handleMouseDown}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
    >
      {area && (
        <Box
          sx={{
            position: 'absolute',
            left: `${area.startX}px`,
            top: `${area.startY}px`,
            width: `${area.width}px`,
            height: `${area.height}px`,
            border: '2px solid #1976d2',
            backgroundColor: 'rgba(25, 118, 210, 0.1)',
            pointerEvents: 'none'
          }}
        />
      )}
    </Box>
  );
};

export default AreaSelection;