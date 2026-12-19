package lstprobe;

import java.nio.file.Files;
import java.nio.file.Path;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Test mod only. Drive ordinary keyboard input and shutdown, never modify stats.
@Mixin(targets = "net.minecraft.client.Minecraft", remap = false)
public abstract class ClientInput {
    @Inject(method = "tick", at = @At("HEAD"), remap = false)
    private void lstProbeInput(CallbackInfo ci) throws Exception {
        if (!Boolean.getBoolean("lst.input")) return;
        if (Files.deleteIfExists(Path.of("quit"))) {
            getClass().getMethod("stop").invoke(this);
        }
        if (Files.deleteIfExists(Path.of("jump"))) {
            Object options = getClass().getField("options").get(this);
            Object key = options.getClass().getField("keyJump").get(options);
            key.getClass().getMethod("setDown", boolean.class).invoke(key, true);
            Files.createFile(Path.of("release"));
            System.out.println("LST_INPUT_JUMP");
            Object listener = getClass().getMethod("getConnection").invoke(this);
            listener.getClass().getMethod("sendCommand", String.class).invoke(listener, "lst current");
            listener.getClass().getMethod("sendCommand", String.class).invoke(listener, "lifetimestats");
        } else if (Files.deleteIfExists(Path.of("release"))) {
            Object options = getClass().getField("options").get(this);
            Object key = options.getClass().getField("keyJump").get(options);
            key.getClass().getMethod("setDown", boolean.class).invoke(key, false);
        }
    }
}
