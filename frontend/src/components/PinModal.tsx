import React from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
} from '@mui/material';

interface PinModalProps {
  open: boolean;
  onClose: () => void;
  onSave: (data: PinData) => void;
}

interface PinData {
  type: 'normal' | 'task' | 'step';
  title?: string;
  comment?: string;
  startDate?: string;
  endDate?: string;
}

const PinModal: React.FC<PinModalProps> = ({ open, onClose, onSave }) => {
  const [formData, setFormData] = React.useState<PinData>({
    type: 'normal',
    title: '',
    comment: '',
  });

  const handleChange = (field: keyof PinData) => (event: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      [field]: event.target.value
    }));
  };

  const handleTypeChange = (event: any) => {
    setFormData(prev => ({
      ...prev,
      type: event.target.value
    }));
  };

  const handleSubmit = () => {
    onSave(formData);
    onClose();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Nuevo Pin</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
          <FormControl fullWidth>
            <InputLabel>Tipo</InputLabel>
            <Select
              value={formData.type}
              onChange={handleTypeChange}
              label="Tipo"
            >
              <MenuItem value="normal">Normal</MenuItem>
              <MenuItem value="task">Tarea</MenuItem>
              <MenuItem value="step">Paso</MenuItem>
            </Select>
          </FormControl>

          {formData.type !== 'normal' && (
            <TextField
              label="Título"
              value={formData.title}
              onChange={handleChange('title')}
              fullWidth
            />
          )}

          <TextField
            label="Comentario"
            value={formData.comment}
            onChange={handleChange('comment')}
            multiline
            rows={4}
            fullWidth
          />

          {formData.type === 'task' && (
            <>
              <TextField
                label="Fecha de inicio"
                type="date"
                value={formData.startDate}
                onChange={handleChange('startDate')}
                InputLabelProps={{ shrink: true }}
                fullWidth
              />
              <TextField
                label="Fecha de fin"
                type="date"
                value={formData.endDate}
                onChange={handleChange('endDate')}
                InputLabelProps={{ shrink: true }}
                fullWidth
              />
            </>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancelar</Button>
        <Button onClick={handleSubmit} variant="contained" color="primary">
          Guardar
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default PinModal;