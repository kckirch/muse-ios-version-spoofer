#import <Foundation/Foundation.h>
NSOperatingSystemVersion ReadFromMeta(void) {
    return NSProcessInfo.processInfo.operatingSystemVersion;
}
