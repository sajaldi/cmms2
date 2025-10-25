import React from 'react';
import { Routes, Route, useParams } from 'react-router-dom';
import { CssBaseline, ThemeProvider, createTheme } from '@mui/material';
import DocumentPage from './components/DocumentPage';
import DocumentList from './components/DocumentList';

const theme = createTheme();

// Wrapper component to get URL parameters
const DocumentPageWrapper = () => {
  const { id } = useParams();
  return <DocumentPage documentId={id || ''} />;
};

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Routes>
        <Route path="/" element={<DocumentList />} />
        <Route path="/documents/:id" element={<DocumentPageWrapper />} />
      </Routes>
    </ThemeProvider>
  );
}

export default App;