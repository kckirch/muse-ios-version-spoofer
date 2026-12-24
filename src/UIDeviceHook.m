#import <Foundation/Foundation.h>
#import <objc/runtime.h>
#ifndef MUSE_HOOK_HOST_TEST
#import <UIKit/UIKit.h>
#else
@interface UIDevice : NSObject
- (NSString *)systemVersion;
@end
@implementation UIDevice
- (NSString *)systemVersion { return @"18.3"; }
@end
#endif

#ifndef MUSE_OS_VERSION
#define MUSE_OS_VERSION @"27.3.1"
#endif

// Sideloaders may change the bundle ID, but normally leave the executable name intact.
static BOOL IsMuse(NSString *bundleIdentifier, NSString *executable) {
    NSString *identifier = bundleIdentifier.lowercaseString ?: @"";
    NSString *name = executable.lowercaseString ?: @"";
    return [identifier isEqualToString:@"com.facebook.hatch"] ||
           [identifier hasPrefix:@"com.facebook.hatch."] ||
           [name isEqualToString:@"hatchapp"];
}

// Hook only UIKit's reported version, matching 3DAppVersionSpoofer.
// No OS files, minimum deployment target, dyld, sysctl, actual API
// availability, authentication, hardware identity or other app is modified.
static NSString *ReportedVersion(__unused id self, __unused SEL cmd) {
    return MUSE_OS_VERSION;
}

static BOOL InstallHookForBundle(NSString *identifier, NSString *executable) {
    if (!IsMuse(identifier, executable)) return NO;
    Class device = NSClassFromString(@"UIDevice");
    if (!device) return NO;
    Method method = class_getInstanceMethod(device, @selector(systemVersion));
    if (!method) return NO;
    method_setImplementation(method, (IMP)ReportedVersion);
    return YES;
}

#ifndef MUSE_HOOK_HOST_TEST
__attribute__((constructor)) static void InstallMuseVersionHook(void) {
    @autoreleasepool {
        NSBundle *bundle = NSBundle.mainBundle;
        if (InstallHookForBundle(bundle.bundleIdentifier, bundle.infoDictionary[@"CFBundleExecutable"])) {
            NSLog(@"[MuseOSVersion] UIDevice.systemVersion override active: %@", MUSE_OS_VERSION);
        }
    }
}
#endif
