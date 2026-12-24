package tempeststudios.lifetimestattracker;

import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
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
        ForgeEvents.listen(RegisterCommandsEvent.class, event ->
                tracker.registerCommands(event.getDispatcher(), OperatorAccess::canRunIdentityCommand));
        ForgeEvents.listen(PlayerEvent.PlayerLoggedInEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player) {
                tracker.join(player, ServerLifecycleHooks.getCurrentServer());
            }
        });
        ForgeEvents.endTick(TickEvent.ServerTickEvent.class, () ->
                tracker.sendScheduledIdentities(ServerLifecycleHooks.getCurrentServer()));
    }
}
