import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Paper, 
  List, 
  ListItem, 
  ListItemText, 
  Typography,
  Container
} from '@mui/material';
import { Link } from 'react-router-dom';
import axios from 'axios';

interface Document {
  id: string;
  title: string;
  file_url: string;
  created_at: string;
}

const DocumentList = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDocuments = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/documents/');
        setDocuments(response.data);
        setLoading(false);
      } catch (err) {
        setError('Error al cargar los documentos');
        setLoading(false);
      }
    };

    fetchDocuments();
  }, []);

  if (loading) {
    return <Typography>Cargando...</Typography>;
  }

  if (error) {
    return <Typography color="error">{error}</Typography>;
  }

  return (
    <Container maxWidth="md">
      <Box sx={{ mt: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Documentos
        </Typography>
        <Paper>
          <List>
            {documents.map((doc) => (
              <ListItem
                key={doc.id}
                component={Link}
                to={`/documents/${doc.id}`}
                sx={{
                  textDecoration: 'none',
                  color: 'inherit',
                  '&:hover': {
                    backgroundColor: 'rgba(0, 0, 0, 0.04)',
                  },
                }}
              >
                <ListItemText
                  primary={doc.title}
                  secondary={new Date(doc.created_at).toLocaleDateString()}
                />
              </ListItem>
            ))}
          </List>
        </Paper>
      </Box>
    </Container>
  );
};

export default DocumentList;