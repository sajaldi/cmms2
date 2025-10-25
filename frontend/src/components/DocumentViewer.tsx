import React, { useState } from 'react';
import { Document, Page, pdfjs } from 'react-pdf';
import { Box, IconButton, Paper, Typography, Tooltip } from '@mui/material';
import ZoomInIcon from '@mui/icons-material/ZoomIn';
import ZoomOutIcon from '@mui/icons-material/ZoomOut';
import NavigateBeforeIcon from '@mui/icons-material/NavigateBefore';
import NavigateNextIcon from '@mui/icons-material/NavigateNext';
import PinDropIcon from '@mui/icons-material/PinDrop';
import CropIcon from '@mui/icons-material/Crop';
import AreaSelection from './AreaSelection';

// Configurar el worker de PDF.js
pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`;

interface DocumentViewerProps {
  url: string;
  onPinClick?: (x: number, y: number) => void;
  onAreaSelect?: (area: { x: number, y: number, width: number, height: number }) => void;
}

const DocumentViewer: React.FC<DocumentViewerProps> = ({ url, onPinClick, onAreaSelect }) => {
  const [numPages, setNumPages] = useState<number | null>(null);
  const [pageNumber, setPageNumber] = useState<number>(1);
  const [scale, setScale] = useState<number>(1.0);
  const [isPinMode, setIsPinMode] = useState<boolean>(false);
  const [isAreaMode, setIsAreaMode] = useState<boolean>(false);

  function onDocumentLoadSuccess({ numPages }: { numPages: number }) {
    setNumPages(numPages);
  }

  const handlePageClick = (event: React.MouseEvent<HTMLDivElement>) => {
    if (!isPinMode) return;

    const { offsetX, offsetY } = event.nativeEvent;
    const element = event.currentTarget;
    const x = (offsetX / element.clientWidth) * 100;
    const y = (offsetY / element.clientHeight) * 100;

    if (onPinClick) {
      onPinClick(x, y);
    }
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <Paper sx={{ p: 1, mb: 2, display: 'flex', alignItems: 'center', gap: 2 }}>
        <Box>
          <IconButton onClick={() => setScale(s => s + 0.1)}>
            <ZoomInIcon />
          </IconButton>
          <IconButton onClick={() => setScale(s => Math.max(0.1, s - 0.1))}>
            <ZoomOutIcon />
          </IconButton>
        </Box>

        <Box>
          <IconButton 
            disabled={pageNumber <= 1} 
            onClick={() => setPageNumber(n => n - 1)}
          >
            <NavigateBeforeIcon />
          </IconButton>
          <Typography component="span">
            {pageNumber} / {numPages || '-'}
          </Typography>
          <IconButton 
            disabled={!numPages || pageNumber >= numPages} 
            onClick={() => setPageNumber(n => n + 1)}
          >
            <NavigateNextIcon />
          </IconButton>
        </Box>

        <Box>
          <Tooltip title="Añadir Pin">
            <IconButton 
              color={isPinMode ? 'primary' : 'default'}
              onClick={() => {
                setIsPinMode(!isPinMode);
                setIsAreaMode(false);
              }}
            >
              <PinDropIcon />
            </IconButton>
          </Tooltip>
          <Tooltip title="Seleccionar Área">
            <IconButton
              color={isAreaMode ? 'primary' : 'default'}
              onClick={() => {
                setIsAreaMode(!isAreaMode);
                setIsPinMode(false);
              }}
            >
              <CropIcon />
            </IconButton>
          </Tooltip>
        </Box>
      </Paper>

      <Box 
        sx={{ 
          flex: 1, 
          overflow: 'auto',
          cursor: isPinMode ? 'crosshair' : 'default',
          position: 'relative'
        }}
      >
        <Box onClick={isPinMode ? handlePageClick : undefined}>
          <Document
            file={url}
            onLoadSuccess={onDocumentLoadSuccess}
            options={{
              cMapUrl: 'cmaps/',
              cMapPacked: true,
            }}
          >
            <Page
              pageNumber={pageNumber}
              scale={scale}
              renderTextLayer={false}
              renderAnnotationLayer={false}
            />
          </Document>
        </Box>
        
        {isAreaMode && (
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              zIndex: 1
            }}
          >
            <AreaSelection onAreaSelected={onAreaSelect || (() => {})} />
          </Box>
        )}
      </Box>
    </Box>
  );
};

export default DocumentViewer;