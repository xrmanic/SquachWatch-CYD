// SquachWatch-CYD -- TENSTAR TS-ESP32-S3, 135x240 ST7789.
// 4MB flash, 2MB quad PSRAM; display and backlight confirmed on hardware by V5.
#pragma once

#define USER_SETUP_INFO "TENSTAR S3 ST7789"
#define ST7789_DRIVER
#define TFT_WIDTH   135
#define TFT_HEIGHT  240
// The 135x240 glass sits in the middle of the controller's 240x320 memory:
// TFT_eSPI knows the 52/40 offsets for this size once it is told to use them.
#define CGRAM_OFFSET

#define TFT_MISO -1
#define TFT_MOSI 35
#define TFT_SCLK 36
#define TFT_CS 7
#define TFT_DC 39
#define TFT_RST 40
// GPIO45 is the backlight. main.cpp controls it with LEDC.

#define TFT_INVERSION_ON     // M5GFX sets invert for this panel

#ifndef SPI_FREQUENCY
#define SPI_FREQUENCY         20000000
#endif
#define SPI_READ_FREQUENCY    16000000

#define LOAD_GLCD
#define LOAD_FONT2
#define LOAD_FONT4
#define SMOOTH_FONT
