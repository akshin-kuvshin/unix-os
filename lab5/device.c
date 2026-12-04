
// author: Danila "akshin_" Axyonov

#include "./include/device.h"

#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/fs.h>
#include <linux/cdev.h>
#include <linux/device.h>
#include <linux/uaccess.h>
#include <linux/errno.h>

#define BASE_MINOR      (ui)0
#define MINOR_COUNT     (ui)1
#define GENERAL_NAME    "tsulab"

struct device_t {
    dev_t           dev;
    struct cdev     cdev;
    struct class*   class;
    struct device*  device;
};

static ssize_t device_read(
    struct file*,
    char* __user    buffer,
    size_t          buffer_length,
    loff_t*)
{
    ul not_copied = clear_user(buffer, buffer_length);
    if (not_copied == buffer_length && buffer_length)
        return -EFAULT;
    return buffer_length - not_copied;
}

static const struct file_operations device_ops = {
    .owner  = THIS_MODULE,
    .read   = device_read,
    .llseek = noop_llseek
};

static struct device_t device_;

int device_create_(void) {
    int error;

    error = alloc_chrdev_region(
        &device_.dev,
        BASE_MINOR,
        MINOR_COUNT,
        GENERAL_NAME
    );
    if (error)
        return error;

    cdev_init(&device_.cdev, &device_ops);
    device_.cdev.owner = THIS_MODULE;
    error = cdev_add(&device_.cdev, device_.dev, MINOR_COUNT);
    if (error)
        goto unregister_region;

    device_.class = class_create(GENERAL_NAME);
    if (IS_ERR(device_.class)) {
        error = PTR_ERR(device_.class);
        goto delete_cdev;
    }

    device_.device = device_create(
        device_.class,
        NULL,
        device_.dev,
        NULL,
        GENERAL_NAME
    );
    if (IS_ERR(device_.device)) {
        error = PTR_ERR(device_.device);
        goto destroy_class;
    }

    return 0;

destroy_class:
    class_destroy(device_.class);

delete_cdev:
    cdev_del(&device_.cdev);

unregister_region:
    unregister_chrdev_region(device_.dev, MINOR_COUNT);

    return error;
}

unsigned int device_major(void) {
    return MAJOR(device_.dev);
}

unsigned int device_minor(void) {
    return MINOR(device_.dev);
}

void device_remove(void) {
    device_destroy(device_.class, device_.dev);
    class_destroy(device_.class);
    cdev_del(&device_.cdev);
    unregister_chrdev_region(device_.dev, MINOR_COUNT);
}
