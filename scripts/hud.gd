extends CanvasLayer
## Sikte, interaktionstext, ledtrådar och läsbara anteckningar.

@onready var prompt: Label = $Prompt
@onready var hint: Label = $Hint
@onready var note_panel: PanelContainer = $NotePanel
@onready var note_title: Label = $NotePanel/Margin/VBox/Title
@onready var note_text: Label = $NotePanel/Margin/VBox/Text
@onready var fade: ColorRect = $Fade

var _hint_tween: Tween


func _ready() -> void:
	note_panel.hide()
	prompt.text = ""
	fade.show()
	create_tween().tween_property(fade, "color:a", 0.0, 3.0)
	show_hint("WASD – gå   ·   Shift – spring   ·   F – ficklampa   ·   E – använd", 9.0)


func set_prompt(text: String) -> void:
	prompt.text = "" if is_reading() else text


func show_hint(text: String, seconds := 5.0) -> void:
	hint.text = text
	hint.modulate.a = 1.0
	if _hint_tween:
		_hint_tween.kill()
	_hint_tween = create_tween()
	_hint_tween.tween_interval(seconds)
	_hint_tween.tween_property(hint, "modulate:a", 0.0, 2.0)


func show_note(title: String, text: String) -> void:
	note_title.text = title
	note_text.text = text + "\n\n[E] Lägg tillbaka"
	note_panel.show()


func hide_note() -> void:
	note_panel.hide()


func is_reading() -> bool:
	return note_panel.visible
