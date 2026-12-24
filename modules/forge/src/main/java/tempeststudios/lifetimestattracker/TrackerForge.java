package tempeststudios.lifetimestattracker;

import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.server.ServerLifecycleHooks;
import tempeststudios.lifetimestattracker.compat.OperatorAccess;

@Mod("lifetime_stat_tracker")
public final class TrackerForge {
    public TrackerForge() {
        ForgeTransport transport = new ForgeTransport();
        ServerTracker tracker = new ServerTracker(transport);
        transport.register(tracker);
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ForgeClient.install(transport);
            return;
        }
        MinecraftForge.EVENT_BUS.addListener((RegisterCommandsEvent event) ->
                tracker.registerCommands(event.getDispatcher(), OperatorAccess::canRunIdentityCommand));
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent event) -> {
            if (event.getEntity() instanceof ServerPlayer player) {
                tracker.join(player, ServerLifecycleHooks.getCurrentServer());
            }
        });
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent event) -> {
            if (event.phase == TickEvent.Phase.END) tracker.sendScheduledIdentities(event.getServer());
        });
    }
}
