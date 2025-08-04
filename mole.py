import pyxel


class Star:
    """宇宙空間を飛ぶ星を管理するクラス"""

    def __init__(self):
        """星の初期化"""
        self.reset()

    def reset(self):
        """星の位置、速度、色をリセットする"""
        # 画面中央から出現
        self.x = pyxel.width / 2
        self.y = pyxel.height / 2
        # 飛んでいく方向をランダムに決定 (0-360度)
        angle = pyxel.rndf(0, 360)
        # 飛んでいく速度をランダムに決定
        speed = pyxel.rndf(0.5, 1.5)
        # x方向とy方向の速度を計算 (Pyxelのsin/cosは度数を引数に取る)
        self.vx = pyxel.cos(angle) * speed
        self.vy = pyxel.sin(angle) * speed
        # Pyxelのカラーパレットから虹色っぽい色をランダムに選択
        self.color = pyxel.rndi(8, 14)

    def update(self):
        """星の状態を更新する"""
        self.x += self.vx
        self.y += self.vy

        # 星が画面外に出たら、中央に戻して再利用する
        if self.x < 0 or self.x >= pyxel.width or self.y < 0 or self.y >= pyxel.height:
            self.reset()

    def draw(self):
        """星を描画する"""
        pyxel.pset(self.x, self.y, self.color)


class Mole:
    """個々のモグラを管理するクラス"""

    def __init__(self, x, y):
        """モグラの初期化"""
        self.x = x
        self.y = y
        # アニメーションの現在のフレーム (0-3)
        self.anim_frame = 0
        # アニメーションの進行方向 (1: 進む, -1: 戻る)
        self.anim_direction = 1
        # 各モグラのアニメーションタイミングをずらすためのオフセット
        self.anim_offset = pyxel.rndi(0, 20)
        # アニメーションの速度（フレーム数）を個別に設定 (小さいほど速い)
        self.anim_speed = pyxel.rndi(4, 10)
        # モグラが前向きか後ろ向きか (後ろ向きの確率を約1/4に設定)
        self.is_front_facing = pyxel.rndi(0, 9) != 0

    def update(self):
        """モグラの状態を更新する"""
        # 個別の速度でアニメーションフレームを更新
        if (pyxel.frame_count + self.anim_offset) % self.anim_speed == 0:
            self.anim_frame += self.anim_direction

            # アニメーションが端に達した時の処理
            if self.anim_frame >= 3:  # 完全に顔を出した
                self.anim_frame = 3
                self.anim_direction = -1
            elif self.anim_frame <= 0:  # 完全に隠れた
                self.anim_frame = 0
                self.anim_direction = 1
                # 次に出る時の向きをランダムに決定 (後ろ向きの確率を約1/4に設定)
                self.is_front_facing = pyxel.rndi(0, 3) != 0
                # 次に出る時の速度もランダムに変更
                self.anim_speed = pyxel.rndi(4, 10)

    def draw(self):
        """モグラを描画する"""
        # 向きによって使用する画像リソースのY座標を決定
        # 前向き: v=192, 後ろ向き: v=208
        v = 192 if self.is_front_facing else 208
        u = self.anim_frame * 16

        # リソースファイルから指定された向きのモグラ画像を描画
        # 透明色として黒(0)を指定
        pyxel.blt(self.x, self.y, 0, u, v, 16, 16, 0)


class App:
    """ゲーム全体を管理するアプリケーションクラス"""

    def __init__(self):
        """アプリケーションの初期化"""
        # 画面サイズとタイトルを設定
        pyxel.init(160, 100, title="Space Mole", fps=60)

        # リソースファイルの読み込み
        try:
            pyxel.load("my_resource.pyxres")
        except pyxel.PyxelError:
            self.resource_loaded = False
        else:
            self.resource_loaded = True

        self.moles = []
        if self.resource_loaded:
            self._setup_moles()

        # 星を初期化
        self.stars = []
        self._setup_stars()

        # メインループの開始
        pyxel.run(self.update, self.draw)

    def _setup_stars(self):
        """星を100個生成する"""
        for _ in range(100):
            self.stars.append(Star())

    def _setup_moles(self):
        """モグラを画面に均等に配置する"""
        rows = 3
        cols = 4
        mole_w, mole_h = 16, 16

        spacing_x = (pyxel.width - mole_w * cols) // (cols + 1)
        spacing_y = (pyxel.height - mole_h * rows) // (rows + 1)

        for r in range(rows):
            for c in range(cols):
                x = spacing_x + c * (mole_w + spacing_x)
                y = spacing_y + r * (mole_h + spacing_y)
                self.moles.append(Mole(x, y))

    def update(self):
        """全体のゲーム状態を更新する"""
        # 星の状態を更新
        for star in self.stars:
            star.update()

        if not self.resource_loaded:
            return

        # モグラの状態を更新
        for mole in self.moles:
            mole.update()

    def draw(self):
        """全体の描画処理を行う"""
        # 背景を黒で塗りつぶす
        pyxel.cls(0)

        # 星を描画
        for star in self.stars:
            star.draw()

        if not self.resource_loaded:
            message = "my_resource.pyxresが見つかりません。"
            text_x = (pyxel.width - len(message) * pyxel.FONT_WIDTH) // 2
            text_y = pyxel.height // 2 - pyxel.FONT_HEIGHT
            pyxel.text(text_x, text_y, message, 7)
            return

        # モグラを描画
        for mole in self.moles:
            mole.draw()


# アプリケーションの実行
App()
