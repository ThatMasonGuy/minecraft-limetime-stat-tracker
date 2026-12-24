package lstshutdown;

import com.electronwill.nightconfig.core.file.FileWatcher;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.common.Mod;

// Disposable server only. These pins leave the default watcher alive even
// without mods. Stop it only after the loader signals completed shutdown.
@Mod("lst_shutdown")
public final class StopWatcher {
    public StopWatcher() {
        EVENT_BUS.addListener((ServerStoppedEvent event) -> {
            FileWatcher.defaultInstance().stop();
            System.out.println("LST_TEST_WATCHER_STOPPED");
        });
    }
}
