import soundcard as sc
import soundfile as sf
from datetime import datetime
import os
import time
import warnings
import numpy as np

# Suprimir avisos de descontinuidade de dados (comum quando não há áudio)
warnings.filterwarnings("ignore", category=sc.SoundcardRuntimeWarning)

class AudioRecorder:
    def __init__(self, output_folder="gravacoes", samplerate=48000,
                 threshold=0.01, check_interval=0.5, silence_duration=2.0):
        """
        Inicializa o gravador de áudio

        Args:
            output_folder: Pasta onde os áudios serão salvos
            samplerate: Taxa de amostragem (Hz)
            threshold: Limiar de amplitude para detectar som (0.0 a 1.0)
            check_interval: Intervalo em segundos para verificar se há som
            silence_duration: Tempo em segundos de silêncio antes de parar a gravação
        """
        self.output_folder = output_folder
        self.samplerate = samplerate
        self.threshold = threshold
        self.check_interval = check_interval
        self.silence_duration = silence_duration

        # Criar pasta de saída se não existir
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            print(f"Pasta '{output_folder}' criada.")

    def get_loopback_device(self):
        """Obtém o dispositivo de loopback (áudio interno do sistema)"""
        try:
            # Obtém o microfone padrão do sistema (loopback)
            loopback = sc.get_microphone(id=str(sc.default_speaker().name), include_loopback=True)
            return loopback
        except Exception as e:
            print(f"Erro ao obter dispositivo de loopback: {e}")
            return None

    def generate_filename(self):
        """Gera um nome de arquivo com timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.output_folder, f"audio_{timestamp}.wav")

    def detect_sound(self, loopback):
        """
        Detecta se há som no áudio capturado

        Args:
            loopback: Dispositivo de loopback

        Returns:
            bool: True se detectou som, False caso contrário
        """
        try:
            with loopback.recorder(samplerate=self.samplerate) as mic:
                # Captura um pequeno intervalo de áudio
                data = mic.record(numframes=int(self.samplerate * self.check_interval))

            # Calcula a amplitude RMS (Root Mean Square)
            rms = np.sqrt(np.mean(data**2))

            return rms > self.threshold
        except Exception as e:
            print(f"Erro ao detectar som: {e}")
            return False

    def record_with_silence_detection(self):
        """Grava áudio enquanto houver som, para quando detectar silêncio prolongado"""
        loopback = self.get_loopback_device()

        if loopback is None:
            print("Não foi possível acessar o dispositivo de áudio.")
            return False

        filename = self.generate_filename()
        audio_chunks = []
        silence_time = 0
        total_time = 0

        try:
            print(f"Iniciando gravação...")
            print(f"Arquivo: {filename}")
            print(f"Gravando... (parará após {self.silence_duration}s de silêncio)")

            with loopback.recorder(samplerate=self.samplerate) as mic:
                while True:
                    # Grava um pequeno chunk
                    chunk = mic.record(numframes=int(self.samplerate * self.check_interval))
                    audio_chunks.append(chunk)
                    total_time += self.check_interval

                    # Calcula RMS do chunk atual
                    rms = np.sqrt(np.mean(chunk**2))

                    if rms > self.threshold:
                        # Som detectado - reseta o contador de silêncio
                        if silence_time > 0:
                            print(f"\nSom retomado! Continuando gravação...")
                        silence_time = 0
                        print(".", end="", flush=True)
                    else:
                        # Silêncio detectado
                        silence_time += self.check_interval
                        print("_", end="", flush=True)

                        if silence_time >= self.silence_duration:
                            print(f"\n\nSilêncio detectado por {self.silence_duration}s. Finalizando gravação...")
                            break

            # Concatena todos os chunks e salva
            if audio_chunks:
                full_audio = np.concatenate(audio_chunks, axis=0)
                sf.write(filename, full_audio, self.samplerate)
                print(f"Gravação salva: {filename}")
                print(f"Duração total: {total_time:.1f} segundos")
                return True
            else:
                print("Nenhum áudio capturado.")
                return False

        except Exception as e:
            print(f"\nErro durante a gravação: {e}")
            return False

    def wait_for_sound(self):
        """Aguarda até detectar som"""
        loopback = self.get_loopback_device()

        if loopback is None:
            return False

        print("Aguardando detecção de som...", end="", flush=True)

        while True:
            if self.detect_sound(loopback):
                print(" Som detectado!")
                return True
            print(".", end="", flush=True)
            time.sleep(0.5)

    def start_continuous_recording(self):
        """Inicia a gravação contínua em loop"""
        print("=" * 60)
        print("SISTEMA DE CAPTURA DE ÁUDIO INTERNO DO PC")
        print("=" * 60)
        print(f"Taxa de amostragem: {self.samplerate} Hz")
        print(f"Pasta de saída: {self.output_folder}")
        print(f"Limiar de detecção: {self.threshold}")
        print(f"Intervalo de verificação: {self.check_interval}s")
        print(f"Tempo de silêncio para parar: {self.silence_duration}s")
        print("\nModo: Gravação inteligente com detecção de silêncio")
        print("- Grava quando detecta som")
        print("- Para após {0}s de silêncio".format(self.silence_duration))
        print("- Se som voltar durante o silêncio, continua gravando")
        print("\nPressione Ctrl+C para parar o sistema.")
        print("=" * 60)

        recording_count = 0

        try:
            while True:
                # Aguarda até detectar som
                if not self.wait_for_sound():
                    print("Não foi possível acessar o dispositivo de áudio.")
                    time.sleep(5)
                    continue

                recording_count += 1
                print(f"\n[Gravação #{recording_count}]")

                success = self.record_with_silence_detection()

                if not success:
                    print("Falha na gravação. Tentando novamente em 5 segundos...")
                    time.sleep(5)
                else:
                    print("\nVoltando ao modo de monitoramento...\n")

        except KeyboardInterrupt:
            print("\n\n" + "=" * 60)
            print("Sistema interrompido pelo usuário.")
            print(f"Total de gravações: {recording_count}")
            print("=" * 60)

def main():
    # Configurações
    OUTPUT_FOLDER = "gravacoes"  # Pasta onde os áudios serão salvos
    SAMPLERATE = 48000  # Taxa de amostragem em Hz
    THRESHOLD = 0.01  # Limiar de detecção de som (0.01 = 1% da amplitude máxima)
    CHECK_INTERVAL = 0.5  # Intervalo de verificação em segundos
    SILENCE_DURATION = 1.5  # Tempo de silêncio antes de parar a gravação

    # Criar e iniciar o gravador
    recorder = AudioRecorder(
        output_folder=OUTPUT_FOLDER,
        samplerate=SAMPLERATE,
        threshold=THRESHOLD,
        check_interval=CHECK_INTERVAL,
        silence_duration=SILENCE_DURATION
    )

    recorder.start_continuous_recording()

if __name__ == "__main__":
    main()
