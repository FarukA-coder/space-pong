# ============================================================================
# effects.py - Parçacık Efekt Sistemi
# ============================================================================
# Çarpışma anında görsel geri bildirim sağlayan parçacık efektleri.
# OOP prensiplerine uygun olarak Particle ve ParticleSystem sınıfları
# ayrı sorumluluk alanlarına sahiptir.
# ============================================================================

import pygame
import random
import math

from src.constants import (
    PARTICLE_COUNT, PARTICLE_LIFETIME, PARTICLE_SPEED,
    PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX
)


class Particle:
    """
    Tek bir parçacık nesnesi.
    
    Kapsülleme: Parçacığın tüm durumu (konum, hız, yaşam süresi)
    nesne içinde saklanır ve dışarıya yalnızca gerekli bilgiler açılır.
    """
    
    def __init__(self, x, y, color):
        """
        Particle yapıcı metodu.
        
        Args:
            x (float): Başlangıç X konumu
            y (float): Başlangıç Y konumu
            color (tuple): Parçacık rengi (RGB)
        """
        self.__x = float(x)
        self.__y = float(y)
        self.__color = color
        
        # Rastgele yön ve hız
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, PARTICLE_SPEED)
        self.__vx = math.cos(angle) * speed
        self.__vy = math.sin(angle) * speed
        
        # Yaşam süresi ve boyut
        self.__lifetime = PARTICLE_LIFETIME + random.randint(-5, 5)
        self.__max_lifetime = self.__lifetime
        self.__size = random.randint(PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX)
    
    def update(self):
        """Parçacığın konumunu ve yaşam süresini günceller."""
        self.__x += self.__vx
        self.__y += self.__vy
        
        # Yavaşlama (sürtünme)
        self.__vx *= 0.95
        self.__vy *= 0.95
        
        # Yaşam süresi azalt
        self.__lifetime -= 1
    
    def draw(self, surface):
        """Parçacığı ekrana çizer (yaşam süresine göre solarak)."""
        if self.__lifetime <= 0:
            return
        
        # Yaşam süresine göre opaklık
        alpha = int(255 * (self.__lifetime / self.__max_lifetime))
        size = max(1, int(self.__size * (self.__lifetime / self.__max_lifetime)))
        
        # Parçacık yüzeyi (alpha destekli)
        particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            particle_surf,
            (*self.__color[:3], alpha),
            (size, size),
            size
        )
        surface.blit(particle_surf, (int(self.__x) - size, int(self.__y) - size))
    
    @property
    def is_alive(self):
        """Parçacık hâlâ aktif mi?"""
        return self.__lifetime > 0


class ParticleSystem:
    """
    Parçacık sistemi yöneticisi.
    
    Birden fazla parçacığı yönetir. Yeni parçacıklar oluşturur,
    günceller ve ömrü biten parçacıkları temizler.
    
    Kapsülleme: Parçacık listesi private, sadece emit/update/draw metodları açık.
    """
    
    def __init__(self):
        """ParticleSystem yapıcı metodu."""
        self.__particles = []
    
    def emit(self, x, y, color, count=PARTICLE_COUNT):
        """
        Belirli konumda parçacık patlaması oluşturur.
        
        Args:
            x (float): Patlama X konumu
            y (float): Patlama Y konumu
            color (tuple): Parçacık rengi
            count (int): Parçacık sayısı
        """
        for _ in range(count):
            self.__particles.append(Particle(x, y, color))
    
    def update(self):
        """Tüm parçacıkları günceller ve ölüleri temizler."""
        for particle in self.__particles:
            particle.update()
        
        # Ömrü biten parçacıkları kaldır
        self.__particles = [p for p in self.__particles if p.is_alive]
    
    def draw(self, surface):
        """Tüm aktif parçacıkları çizer."""
        for particle in self.__particles:
            particle.draw(surface)
    
    def clear(self):
        """Tüm parçacıkları temizler."""
        self.__particles.clear()
    
    @property
    def particle_count(self):
        """Aktif parçacık sayısı."""
        return len(self.__particles)
