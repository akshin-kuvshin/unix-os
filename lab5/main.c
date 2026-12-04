// author: Danila "akshin_" Axyonov

#include <linux/module.h>
#include <linux/init.h>
#include <linux/printk.h>

#include "./include/device.h"

#define GENERAL_NAME        "tsulab"
#define OLD_INIT_MESSAGE    "Welcome to the Tomsk State University"
#define OLD_EXIT_MESSAGE    "Tomsk State University forever!"
#define MODULE_LICENSE_     "GPL"
#define MODULE_DESCRIPTION_ "unix-os/lab5 - a simple Linux kernel module that emulates /dev/zero character device via /dev/tsulab"

static int __init tsulab_init(void) {
    int error = device_create_();
    if (error)
        return error;
    pr_info("[%s]: /dev/%s character device created (major=%u, minor=%u)\n",
            GENERAL_NAME,
            GENERAL_NAME,
            device_major(),
            device_minor());

    pr_info("[%s]: module loaded\n", GENERAL_NAME);
    pr_info("[%s]: %s\n", GENERAL_NAME, OLD_INIT_MESSAGE);
    return 0;
}

static void __exit tsulab_exit(void) {
    device_remove();
    pr_info("[%s]: /dev/%s character device removed\n", GENERAL_NAME, GENERAL_NAME);

    pr_info("[%s]: %s\n", GENERAL_NAME, OLD_EXIT_MESSAGE);
    pr_info("[%s]: module unloaded\n", GENERAL_NAME);
}

module_init(tsulab_init);
module_exit(tsulab_exit);

MODULE_LICENSE(MODULE_LICENSE_);
MODULE_DESCRIPTION(MODULE_DESCRIPTION_);
