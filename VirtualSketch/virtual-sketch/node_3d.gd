extends Node3D

@export var velocidade_base: float = 15.0
var tempo_checagem: float = 1.0 
var timer: float = 0.0

@onready var caminho_pasta = ProjectSettings.globalize_path("res://").path_join("../Blender/Golfinho/")

var camera: Camera3D

func _ready():
	# 1. Configuração de Câmera e Luz
	camera = Camera3D.new()
	add_child(camera)
	camera.position = Vector3(0, 0, 15)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 20

	var luz = DirectionalLight3D.new()
	add_child(luz)
	luz.rotation_degrees = Vector3(-45, 45, 0)

	# 2. Fundo
	var fundo = Sprite3D.new()
	if FileAccess.file_exists("res://Background.png"):
		fundo.texture = load("res://Background.png") 
	fundo.position.z = -10
	fundo.shaded = false
	fundo.scale = Vector3(45, 45, 1) 
	add_child(fundo)

func _process(delta):
	timer += delta
	if timer >= tempo_checagem:
		verificar_e_consumir_pasta()
		timer = 0.0

func verificar_e_consumir_pasta():
	var dir = DirAccess.open(caminho_pasta)
	if dir:
		dir.list_dir_begin()
		var nome_arquivo = dir.get_next()
		
		while nome_arquivo != "":
			if nome_arquivo.ends_with(".glb"):
				var caminho_completo = caminho_pasta.path_join(nome_arquivo)
				var sucesso = carregar_golfinho_externo(caminho_completo)
				
				if sucesso:
					dir.remove(nome_arquivo)
						
			nome_arquivo = dir.get_next()

func carregar_golfinho_externo(caminho_completo) -> bool:
	var gltf_doc = GLTFDocument.new()
	var gltf_state = GLTFState.new()
	var erro = gltf_doc.append_from_file(caminho_completo, gltf_state)
	
	if erro == OK:
		var novo_golfinho = gltf_doc.generate_scene(gltf_state)
		add_child(novo_golfinho)
		
		novo_golfinho.position.y = randf_range(-6.0, 6.0)
		var v_aleatoria = randf_range(velocidade_base, velocidade_base + 5.0)
		
		configurar_movimento_golfinho(novo_golfinho, v_aleatoria)
		return true 
	return false

func configurar_movimento_golfinho(obj, velocidade):
	var script_movimento = GDScript.new()
	# Aqui corrigimos a rotação e a busca pela animação
	script_movimento.source_code = """
extends Node3D

var vel = """ + str(velocidade) + """
var direita = true
var anim_player: AnimationPlayer

func _ready():
	# Busca o AnimationPlayer em todos os filhos, caso a estrutura mude
	encontrar_animacao(self)
	if anim_player:
		if anim_player.has_animation("ArmatureAction"):
			var a = anim_player.get_animation("ArmatureAction")
			a.loop_mode = 1 # Animation.LOOP_LINEAR
			anim_player.play("ArmatureAction")

func encontrar_animacao(no):
	for filho in no.get_children():
		if filho is AnimationPlayer:
			anim_player = filho
			return
		encontrar_animacao(filho)

func _process(delta):
	var cam = get_viewport().get_camera_3d()
	if not cam: return

	if direita:
		position.x += vel * delta
		# Ajuste de rotação para ficar de lado (tente 90 ou -90 se estiver ao contrário)
		rotation_degrees.y = 90
	else:
		position.x -= vel * delta
		rotation_degrees.y = 270
	
	var pos_tela = cam.unproject_position(global_position)
	var largura_tela = get_viewport().get_visible_rect().size.x
	
	if pos_tela.x >= largura_tela:
		direita = false
	elif pos_tela.x <= 0:
		direita = true
	"""
	script_movimento.reload()
	obj.set_script(script_movimento)
