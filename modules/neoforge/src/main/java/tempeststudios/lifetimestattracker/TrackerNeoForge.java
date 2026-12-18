package tempeststudios.lifetimestattracker;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.commands.CommandSourceStack;
import java.util.function.Predicate;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;
import tempeststudios.lifetimestattracker.compat.OperatorAccess;

@Mod("lifetime_stat_tracker")
public final class TrackerNeoForge {
    @SuppressWarnings("unchecked")
    private static Predicate<CommandSourceStack> commandVisibility() {
        try {
            // CommandBox (26.4+) rejects arbitrary predicates when building the
            // suggestion tree. The shared executor checks the actual player
            // against the op list even when the command is visible to everyone.
            Class.forName("net.minecraft.commands.CommandBox");
            return (Predicate<CommandSourceStack>) Class.forName("net.minecraft.server.permissions.PermissionProviderCheck")
                    .getField("ALWAYS_PASS").get(null);
        } catch (ClassNotFoundException oldCommandTree) {
            return OperatorAccess::canRunIdentityCommand;
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Unsupported command suggestions", failure);
        }
    }

    public TrackerNeoForge(IEventBus modBus, Dist side) {
        NeoTransport transport = new NeoTransport();
        ServerTracker tracker = new ServerTracker(transport);
        modBus.addListener(RegisterPayloadHandlersEvent.class, event -> transport.register(event, tracker));
        if (side == Dist.CLIENT) {
            NeoClient.install(transport);
            return;
        }
        IEventBus events = NeoForge.EVENT_BUS;
        events.addListener(RegisterCommandsEvent.class,
                event -> tracker.registerCommands(event.getDispatcher(), commandVisibility()));
        events.addListener(PlayerEvent.PlayerLoggedInEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player) {
                tracker.join(player, ServerLifecycleHooks.getCurrentServer());
            }
        });
        events.addListener(ServerTickEvent.Post.class, event -> tracker.sendScheduledIdentities(event.getServer()));
    }
}
