#import <Foundation/Foundation.h>
#import <dlfcn.h>
extern void MuseCompatTestInstall(void);
static BOOL equal(NSOperatingSystemVersion a, NSOperatingSystemVersion b) {
    return a.majorVersion==b.majorVersion && a.minorVersion==b.minorVersion && a.patchVersion==b.patchVersion;
}
int main(int argc, char **argv) {
    if (argc!=2) return 1;
    @autoreleasepool {
        void *lib=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);
        if (!lib) return 2;
        NSOperatingSystemVersion (*readMeta)(void)=dlsym(lib,"ReadFromMeta");
        if (!readMeta) return 3;
        NSOperatingSystemVersion real=NSProcessInfo.processInfo.operatingSystemVersion;
        MuseCompatTestInstall();
        if (!equal(NSProcessInfo.processInfo.operatingSystemVersion, real)) return 4;
        if (!equal(readMeta(), (NSOperatingSystemVersion){27,3,1})) return 5;
        puts("PASS: Meta caller reports 27.3.1; ordinary Foundation caller reports actual OS");
    }
    return 0;
}
