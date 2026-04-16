# ============================================================================
# sound_manager.py - Ses Yönetim Sistemi
# ============================================================================
# Kapsülleme (Encapsulation) prensibi: Tüm ses işlemleri tek bir
# sınıf içinde yönetilir. Ses dosyaları yerine programatik olarak
# üretilen sesler kullanılır (harici dosya bağımlılığını azaltır).
# ============================================================================

import pygame
import numpy as np
import io


class SoundManager:
    """
    Oyun seslerini yöneten sınıf.
    
    Kapsülleme: Ses nesneleri private alanlarla saklanır.
    Tüm ses işlemleri bu sınıf üzerinden yapılır.
    """
    
    def __init__(self):
        """SoundManager yapıcı metodu. Sesleri programatik olarak oluşturur."""
        self.__initialized = False
        self.__sounds = {}
        self.__muted = False
        
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.__initialized = True
            self._generate_sounds()
        except Exception:
            # Ses sistemi başlatılamazsa sessiz modda devam et
            self.__initialized = False
    
    def _generate_sounds(self):
        """Programatik olarak ses efektleri oluşturur."""
        if not self.__initialized:
            return
        
        # Raket çarpma sesi (kısa, keskin)
        self.__sounds["paddle_hit"] = self._create_beep(
            frequency=600, duration=0.05, volume=0.4
        )
        
        # Duvar çarpma sesi
        self.__sounds["wall_hit"] = self._create_beep(
            frequency=400, duration=0.03, volume=0.3
        )
        
        # Skor sesi
        self.__sounds["score"] = self._create_beep(
            frequency=300, duration=0.2, volume=0.5
        )
        
        # Menü seçim sesi
        self.__sounds["menu_select"] = self._create_beep(
            frequency=800, duration=0.04, volume=0.3
        )
        
        # Kazanma sesi
        self.__sounds["win"] = self._create_beep(
            frequency=1000, duration=0.3, volume=0.5
        )
    
    def _create_beep(self, frequency=440, duration=0.1, volume=0.5):
        """
        Belirli frekansta bir beep sesi oluşturur.
        
        Args:
            frequency (int): Frekans (Hz)
            duration (float): Süre (saniye)
            volume (float): Ses seviyesi (0.0 - 1.0)
            
        Returns:
            pygame.mixer.Sound: Oluşturulan ses nesnesi
        """
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        
        # Sinüs dalgası oluştur
        t = np.linspace(0, duration, n_samples, False)
        wave = np.sin(2 * np.pi * frequency * t)
        
        # Fade in/out (tıklama sesini önle)
        fade_samples = min(100, n_samples // 4)
        fade_in = np.linspace(0, 1, fade_samples)
        fade_out = np.linspace(1, 0, fade_samples)
        wave[:fade_samples] *= fade_in
        wave[-fade_samples:] *= fade_out
        
        # Normalize ve 16-bit integer'a dönüştür
        wave = (wave * volume * 32767).astype(np.int16)
        
        # Stereo için iki kanal
        stereo_wave = np.column_stack((wave, wave))
        
        sound = pygame.mixer.Sound(buffer=stereo_wave.tobytes())
        return sound
    
    def play(self, sound_name):
        """
        Belirli bir sesi çalar.
        
        Args:
            sound_name (str): Ses adı ("paddle_hit", "wall_hit", "score", vb.)
        """
        if self.__initialized and not self.__muted and sound_name in self.__sounds:
            self.__sounds[sound_name].play()
    
    def toggle_mute(self):
        """Sesi açar/kapatır."""
        self.__muted = not self.__muted
        return self.__muted
    
    @property
    def is_muted(self):
        """Ses kapalı mı?"""
        return self.__muted
    
    @property
    def is_initialized(self):
        """Ses sistemi başlatıldı mı?"""
        return self.__initialized
