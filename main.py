from ursina import *

app = Ursina()

# --- Configuration ---
window.title = 'VoxelArt3D'
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = True

# --- State ---
class VoxelState:
    current_color = color.white
    voxels = []

state = VoxelState()

# --- Voxel Entity ---
class Voxel(Button):
    def __init__(self, position=(0,0,0), color=color.white):
        super().__init__(
            parent=scene,
            position=position,
            model='cube',
            origin_y=0.5,
            texture='white_cube',
            color=color,
            highlight_color=color.tint(.2),
        )
        self.shader = lit_with_shadows_shader # Enable lighting

    def input(self, key):
        if self.hovered:
            if key == 'left mouse down':
                hit_info = raycast(camera.world_position, camera.forward, distance=100)
                if hit_info.hit:
                    # Place a new voxel against the face we hit
                    new_pos = hit_info.entity.position + hit_info.normal
                    v = Voxel(position=new_pos, color=state.current_color)
                    state.voxels.append(v)
            
            if key == 'right mouse down':
                state.voxels.remove(self)
                destroy(self)

# --- Scene Setup ---
# Create a base platform (bedrock) that cannot be deleted easily
base_plate = Voxel(position=(0,-1,0), color=color.gray)
base_plate.scale = (20, 1, 20)
base_plate.on_click = None # Remove default click behavior if we wanted, but we want to build on it.
# We'll override the base_plate input to ONLY allow adding, not deleting itself
def base_input(key):
    if base_plate.hovered and key == 'left mouse down':
        hit_info = raycast(camera.world_position, camera.forward, distance=100)
        if hit_info.hit:
            new_pos = hit_info.entity.position + hit_info.normal
            v = Voxel(position=new_pos, color=state.current_color)
            state.voxels.append(v)
base_plate.input = base_input
state.voxels.append(base_plate)

# Lights
Pivot = Entity()
DirectionalLight(parent=Pivot, y=2, z=3, shadows=True, rotation=(45, -45, 45))
AmbientLight(parent=scene, color=color.rgba(100, 100, 100, 0.1))

# Camera
editor_camera = EditorCamera()

# --- UI ---
def set_color(c):
    state.current_color = c

def create_ui():
    info_text = Text(
        text='L-Click: Build | R-Click: Destroy | Mid-Click/Alt: Rotate Cam',
        position=window.top_left,
        origin=(-0.5, 0.5),
        scale=1,
        background=True
    )
    
    # Color Palette
    colors = [color.white, color.red, color.orange, color.yellow, 
              color.green, color.cyan, color.blue, color.violet, 
              color.magenta, color.black]
    
    for i, col in enumerate(colors):
        b = Button(
            parent=camera.ui,
            model='quad',
            scale=0.05,
            color=col,
            x=-0.45 + (i * 0.06),
            y=-0.45
        )
        b.on_click = Func(set_color, col)

create_ui()

# --- Run ---
if __name__ == '__main__':
    app.run()
