// author: Danila "akshin_" Axyonov

#pragma once

typedef unsigned int ui;
typedef unsigned long ul;

int device_create_(void);
ui device_major(void);
ui device_minor(void);
void device_remove(void);
