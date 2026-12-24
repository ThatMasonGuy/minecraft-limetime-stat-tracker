package tempeststudios.lifetimestattracker;

import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.loading.FMLPaths;

final class ForgeClient {
    static void install(ForgeTransport transport) {
        ClientTracker<CommandSourceStack> tracker = new ClientTracker<>(CommandSourceStack::sendSystemMessage, version -> {
            var listener = Minecraft.getInstance().getConnection();
            return listener != null && transport.request(listener.getConnection(), version);
        });
        transport.receive = (id, name) -> {
            LifetimeStatsManager.get().onServerWorldIdentity(id, name);
            LifetimeStatsManager.get().requestStatsNow("server-world-identity", true);
        };
        MinecraftForge.EVENT_BUS.addListener((RegisterClientCommandsEvent event) ->
                tracker.registerCommands(event.getDispatcher()));
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingIn event) -> tracker.join());
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> tracker.disconnect());
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent event) -> {
            if (event.phase != TickEvent.Phase.END) return;
            LifetimeStatsManager.get().init(FMLPaths.GAMEDIR.get(), FMLPaths.CONFIGDIR.get());
            tracker.tick(Minecraft.getInstance().player != null);
        });
    }
}
