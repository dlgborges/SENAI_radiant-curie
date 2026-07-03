import os
import tempfile
from utils.logger import logger

class TranscriptionService:
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self.load_error = None

    def _lazy_load_model(self):
        """Attempts to load faster-whisper Model. Done lazily to save startup memory."""
        if self.model_loaded:
            return

        try:
            logger.info("Initializing faster-whisper (model size: tiny, device: cpu)...")
            from faster_whisper import WhisperModel
            
            # Use CPU and int8 quantization to minimize memory footprint (~100MB RAM max)
            self.model = WhisperModel("tiny", device="cpu", compute_type="int8")
            self.model_loaded = True
            logger.info("faster-whisper model loaded successfully.")
        except Exception as e:
            self.load_error = str(e)
            logger.error(f"Failed to load faster-whisper: {e}. Falling back to mock transcription.")
            self.model_loaded = False

    def transcribe(self, audio_bytes: bytes, content_type: str = "audio/wav") -> str:
        """Transcribes audio bytes into text. Falls back to mock text if model loading fails."""
        if not audio_bytes:
            return ""

        # 1. Write the audio buffer to a temporary file so whisper/ffmpeg can process it
        temp_file_path = None
        try:
            # Detect extension
            suffix = ".wav"
            if "webm" in content_type:
                suffix = ".webm"
            elif "mp3" in content_type:
                suffix = ".mp3"
            elif "ogg" in content_type:
                suffix = ".ogg"

            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
                temp_audio.write(audio_bytes)
                temp_file_path = temp_audio.name

            # 2. Try to lazy load the model and run transcription
            self._lazy_load_model()
            
            if self.model_loaded and self.model:
                logger.info(f"Running faster-whisper transcription on file: {temp_file_path}")
                segments, info = self.model.transcribe(temp_file_path, beam_size=1)
                
                # Consolidate segments text
                transcribed_text = " ".join([segment.text for segment in segments]).strip()
                logger.info(f"Transcription completed. Language detected: {info.language}")
                return transcribed_text
            else:
                # Fallback implementation
                logger.warning("Using mock transcription due to missing/failed model initialization.")
                return self._mock_transcription(audio_bytes)
                
        except Exception as e:
            logger.error(f"Error during transcription process: {e}")
            return f"[Erro na transcrição: {e}. Transcrição simulada: {self._mock_transcription(audio_bytes)}]"
            
        finally:
            # 3. Clean up the temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except Exception as e:
                    logger.warning(f"Failed to delete temp audio file {temp_file_path}: {e}")

    def _mock_transcription(self, audio_bytes: bytes) -> str:
        """Simulates transcription for local testing or when memory is constrained."""
        # Simple analysis of bytes length to vary output slightly
        byte_len = len(audio_bytes)
        
        # A list of simulated phrases for the observation logs
        simulated_phrases = [
            "Observo uma imagem nítida com boa luminosidade e presença de rostos na cena.",
            "Captura de tela indicando iluminação fraca, necessitando de ajustes de balanço de branco.",
            "Esta gravação de áudio relata a presença de objetos detectados na área central da tela.",
            "Análise visual concluída com sucesso. Tons azuis e cinzas dominam o enquadramento.",
            "O áudio de observação descreve um ambiente de trabalho profissional com foco em tecnologia."
        ]
        
        # Choose a phrase deterministically based on bytes size
        idx = byte_len % len(simulated_phrases)
        return simulated_phrases[idx]
