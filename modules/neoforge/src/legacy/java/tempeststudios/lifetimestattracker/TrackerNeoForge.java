package tempeststudios.lifetimestattracker;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.TickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;
import tempeststudios.lifetimestattracker.compat.OperatorAccess;

@Mod("lifetime_stat_tracker")
public final class TrackerNeoForge {
    public TrackerNeoForge() {
        LegacyNetwork network = network();
        ServerTracker tracker = new ServerTracker(network);
        network.register(tracker);
        if (FMLEnvironment.dist == Dist.CLIENT) {
            NeoClient.install(network);
            return;
        }
        IEventBus events = NeoForge.EVENT_BUS;
        events.addListener(RegisterCommandsEvent.class,
                event -> tracker.registerCommands(event.getDispatcher(), OperatorAccess::canRunIdentityCommand));
        events.addListener(PlayerEvent.PlayerLoggedInEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player) {
                tracker.join(player, ServerLifecycleHooks.getCurrentServer());
            }
        });
        events.addListener(TickEvent.ServerTickEvent.class, event -> {
            if (event.phase == TickEvent.Phase.END) tracker.sendScheduledIdentities(event.getServer());
        });
    }

    private static LegacyNetwork network() {
        try {
            Class.forName("net.neoforged.neoforge.network.event.RegisterPayloadHandlerEvent");
            return new PlayNetwork();
        } catch (ClassNotFoundException early) {
            return new SimpleNetwork();
        }
    }
}
