#import <Foundation/Foundation.h>
#ifndef MUSE_HOST_TEST
#import <UIKit/UIKit.h>
#endif
#import <objc/runtime.h>
#import <dlfcn.h>
#import <string.h>

// Version reporting only. Never alter OS availability, authentication, codes,
// device attestation, or processes other than the selected Muse app.
static const NSOperatingSystemVersion reported = {27, 3, 1};
static NSOperatingSystemVersion (*originalVersion)(id, SEL);

static BOOL isMuse(NSString *identifier, NSString *executable) {
    NSString *bid = identifier.lowercaseString ?: @"";
    return [bid isEqualToString:@"com.facebook.hatch"] ||
        [bid hasPrefix:@"com.facebook.hatch."] ||
        [executable.lowercaseString isEqualToString:@"hatchapp"];
}

static BOOL metaCaller(const void *address) {
    Dl_info info = {0};
    if (!dladdr(address, &info) || !info.dli_fname) return NO;
    // Match the exact SDK image, not an arbitrary Foundation caller. The
    // version availability checks of iOS remain honest.
    const char *name = strrchr(info.dli_fname, '/');
    name = name ? name + 1 : info.dli_fname;
    return strcmp(name, "HCHNetworkStack") == 0;
}

static NSOperatingSystemVersion metaVersion(id self, SEL cmd) {
    if (metaCaller(__builtin_return_address(0))) return reported;
    return originalVersion(self, cmd);
}

#ifndef MUSE_HOST_TEST
static NSString *deviceVersion(__unused id self, __unused SEL cmd) {
    return @"27.3.1";
}

#endif

static void installProcessHook(void) {
    Method getter = class_getInstanceMethod(NSProcessInfo.processInfo.class, @selector(operatingSystemVersion));
    if (getter) {
        originalVersion = (void *)method_getImplementation(getter);
        method_setImplementation(getter, (IMP)metaVersion);
    }
}

#ifdef MUSE_HOST_TEST
void MuseCompatTestInstall(void) { installProcessHook(); }
#else
__attribute__((constructor)) static void install(void) {
    @autoreleasepool {
        NSBundle *bundle = NSBundle.mainBundle;
        if (!isMuse(bundle.bundleIdentifier, bundle.infoDictionary[@"CFBundleExecutable"])) return;
        installProcessHook();
        Method device = class_getInstanceMethod(UIDevice.class, @selector(systemVersion));
        if (device) method_setImplementation(device, (IMP)deviceVersion);
        NSLog(@"[MuseOSVersion] Scoped standalone version override installed");
    }
}

#endif
