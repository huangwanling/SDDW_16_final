import gradio as gr
import service


def build_app():
    with gr.Blocks(title="AI 社團活動報名系統") as demo:
        gr.Markdown("# AI 社團活動報名系統")
        gr.Markdown("使用說明：輸入姓名與一句話即可報名，也能查詢各社團剩餘名額或用編號取消報名。")


        with gr.Tab("報名"):
            name_in = gr.Textbox(label="姓名")
            msg_in = gr.Textbox(label="報名內容（例如：我想報名吉他社，我們 2 個人）")
            submit_btn = gr.Button("送出報名")
            reg_out = gr.Textbox(label="結果", interactive=False)
            submit_btn.click(service.register_activity, inputs=[name_in, msg_in], outputs=reg_out)

        with gr.Tab("各社團名額"):
            quota_btn = gr.Button("重新整理名額")
            quota_table = gr.Dataframe(
                headers=["社團", "已報名人數", "剩餘名額"],
                value=service.list_club_quotas(),
                interactive=False,
            )
            quota_btn.click(service.list_club_quotas, outputs=quota_table)

        with gr.Tab("取消報名"):
            reg_id_in = gr.Textbox(label="報名編號")
            cancel_btn = gr.Button("取消報名")
            cancel_out = gr.Textbox(label="取消結果", interactive=False)
            cancel_btn.click(service.cancel_registration, inputs=reg_id_in, outputs=cancel_out)

    return demo


if __name__ == "__main__":
    app = build_app()
    app.launch()
