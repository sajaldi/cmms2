import React, { useState, useEffect } from 'react';
import { Box, Paper, Typography } from '@mui/material';
import DocumentViewer from './DocumentViewer';
import PinModal from './PinModal';
import { fetchDocument, createPin, createArea } from '../services/api';

interface DocumentPageProps {
  documentId: string;
}

const DocumentPage: React.FC<DocumentPageProps> = ({ documentId }) => {
  const [document, setDocument] = useState<any>(null);
  const [isPinModalOpen, setIsPinModalOpen] = useState(false);
  const [selectedCoordinates, setSelectedCoordinates] = useState<{ x: number, y: number } | null>(null);

  useEffect(() => {
    const loadDocument = async () => {
      try {
        const data = await fetchDocument(documentId);
        setDocument(data);
      } catch (error) {
        console.error('Error loading document:', error);
      }
    };

    loadDocument();
  }, [documentId]);

  const handlePinClick = (x: number, y: number) => {
    setSelectedCoordinates({ x, y });
    setIsPinModalOpen(true);
  };

  const handlePinCreate = async (pinData: any) => {
    if (!selectedCoordinates) return;

    try {
      await createPin({
        ...pinData,
        document: documentId,
        x: selectedCoordinates.x,
        y: selectedCoordinates.y,
      });
      setIsPinModalOpen(false);
      setSelectedCoordinates(null);
    } catch (error) {
      console.error('Error creating pin:', error);
    }
  };

  const handleAreaSelect = async (area: { x: number, y: number, width: number, height: number }) => {
    try {
      await createArea({
        ...area,
        document: documentId,
      });
    } catch (error) {
      console.error('Error creating area:', error);
    }
  };

  if (!document) {
    return <Typography>Loading...</Typography>;
  }

  return (
    <Box sx={{ height: '100vh', p: 2 }}>
      <Paper sx={{ height: '100%' }}>
        <DocumentViewer
          url={document.file_url}
          onPinClick={handlePinClick}
          onAreaSelect={handleAreaSelect}
        />
      </Paper>

      <PinModal
        open={isPinModalOpen}
        onClose={() => setIsPinModalOpen(false)}
        onSave={handlePinCreate}
      />
    </Box>
  );
};

export default DocumentPage;