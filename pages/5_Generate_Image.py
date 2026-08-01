from pathlib import Path

import streamlit as st

from services.ui import apply_global_styles

from database.db import (
    init_database,
    get_all_projects
)

from database.prompt_db import (
    init_prompt_database,
    get_prompts_by_project_id
)

from database.image_db import (
    init_image_database,
    save_generated_image
)

from services.image_models import (
    get_all_image_models
)

from services.image_storage import (
    ImageStorageError,
    save_image_from_url,
    get_absolute_image_path,
    delete_local_image
)

from services.providers.fal_image_provider import (
    FalImageGenerationError,
    GPT_IMAGE_SIZES,
    generate_image
)


# =========================================================
# Page Settings
# =========================================================

st.set_page_config(
    page_title="Generate Image | BrandScape AI",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# تحميل التصميم الاحترافي
apply_global_styles()


# التأكد من وجود جداول قاعدة البيانات
init_database()
init_prompt_database()
init_image_database()


# =========================================================
# Page Header
# =========================================================

st.title("🖼️ توليد خلفية البراند")

st.write(
    """
    اختر المشروع والاتجاه الإبداعي والمقاس المناسب،
    ثم ولّد خلفية احترافية واحفظها مباشرة داخل مكتبة المشروع.
    """
)

st.divider()


# =========================================================
# Helper Functions
# =========================================================

def suggest_aspect_ratio(design_type):
    """
    اقتراح نسبة أبعاد مناسبة حسب نوع التصميم.
    """

    suggestions = {
        "Instagram Post": "1:1",
        "Instagram Story": "9:16",
        "Facebook Post": "4:5",
        "Website Banner": "16:9",
        "YouTube Thumbnail": "16:9",
        "Advertisement": "4:5",
        "Presentation Cover": "16:9",
        "Brochure": "3:4",
        "Other": "1:1"
    }

    return suggestions.get(
        design_type,
        "1:1"
    )


# =========================================================
# Projects
# =========================================================

projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة. "
        "أنشئ مشروعًا جديدًا أولًا."
    )

    st.page_link(
        "pages/1_New_Project.py",
        label="✦ إنشاء مشروع جديد",
        use_container_width=True
    )

else:
    # =====================================================
    # 1. Project Selection
    # =====================================================

    st.subheader("1️⃣ اختيار المشروع")

    project_options = {}

    for project in projects:
        project_label = (
            f"#{project['id']} — "
            f"{project['company_name']} — "
            f"{project['design_type']}"
        )

        project_options[project_label] = project

    selected_project_label = st.selectbox(
        "المشروع",
        list(project_options.keys())
    )

    selected_project = project_options[
        selected_project_label
    ]

    selected_project_id = selected_project["id"]

    project_info_col1, project_info_col2 = st.columns(2)

    with project_info_col1:
        st.caption(
            f"نوع التصميم: "
            f"{selected_project['design_type']}"
        )

    with project_info_col2:
        st.caption(
            f"الأسلوب البصري: "
            f"{selected_project['visual_style']}"
        )

    st.divider()

    # =====================================================
    # Project Prompts
    # =====================================================

    prompts = get_prompts_by_project_id(
        selected_project_id
    )

    if not prompts:
        st.warning(
            "هذا المشروع لا يحتوي على اتجاه إبداعي محفوظ. "
            "أنشئ اتجاهًا جديدًا من صفحة تحليل المشروع أولًا."
        )

        st.page_link(
            "pages/3_AI_Analysis.py",
            label="فتح تحليل المشروع",
            use_container_width=True
        )

    else:
        # =================================================
        # 2. Prompt Selection
        # =================================================

        st.subheader("2️⃣ اختيار الاتجاه الإبداعي")

        prompt_options = {}

        for prompt in prompts:
            prompt_source = prompt["prompt_source"]

            if prompt_source == "gemini":
                source_text = "تحليل ذكي"
            else:
                source_text = "تحليل احتياطي"

            prompt_label = (
                f"اتجاه #{prompt['id']} — "
                f"{source_text} — "
                f"{prompt['created_at']}"
            )

            prompt_options[prompt_label] = prompt

        selected_prompt_label = st.selectbox(
            "الاتجاه الإبداعي المحفوظ",
            list(prompt_options.keys())
        )

        selected_prompt = prompt_options[
            selected_prompt_label
        ]

        with st.expander(
            "معاينة تفاصيل الاتجاه قبل التوليد"
        ):
            creative_direction = selected_prompt.get(
                "creative_direction",
                ""
            )

            if creative_direction:
                st.markdown("#### الاتجاه الإبداعي")

                st.write(
                    creative_direction
                )

                st.divider()

            st.text_area(
                "الوصف البصري الرئيسي",
                value=selected_prompt[
                    "main_prompt"
                ],
                height=240,
                disabled=True,
                key=(
                    f"generation_main_prompt_"
                    f"{selected_prompt['id']}"
                )
            )

            st.text_area(
                "العناصر والمحتويات الممنوعة",
                value=selected_prompt[
                    "prohibition_prompt"
                ],
                height=160,
                disabled=True,
                key=(
                    f"generation_prohibition_prompt_"
                    f"{selected_prompt['id']}"
                )
            )

        st.divider()

        # =================================================
        # 3. Model Selection
        # =================================================

        st.subheader("3️⃣ اختيار مستوى التوليد")

        image_models = get_all_image_models()

        model_options = {}

        for model_key, model in image_models.items():
            model_label = (
                f"{model['display_name']} — "
                f"{model['tier']}"
            )

            model_options[model_label] = model_key

        selected_model_label = st.selectbox(
            "خيار التوليد",
            list(model_options.keys())
        )

        selected_model_key = model_options[
            selected_model_label
        ]

        selected_model = image_models[
            selected_model_key
        ]

        st.info(
            selected_model["description"]
        )

        st.divider()

        # =================================================
        # 4. Size and Resolution
        # =================================================

        st.subheader("4️⃣ اختيار المقاس والجودة")

        aspect_ratio_options = {
            "1:1 — منشور مربع": "1:1",
            "4:5 — منشور طولي": "4:5",
            "9:16 — Story أو Reel": "9:16",
            "16:9 — Banner أو YouTube": "16:9",
            "3:4 — تصميم طولي": "3:4",
            "4:3 — تصميم عرضي": "4:3",
            "2:3 — تصميم طولي طويل": "2:3",
            "3:2 — تصميم عرضي طويل": "3:2",
            "5:4 — تصميم عرضي متوسط": "5:4"
        }

        recommended_ratio = suggest_aspect_ratio(
            selected_project["design_type"]
        )

        ratio_labels = list(
            aspect_ratio_options.keys()
        )

        default_ratio_index = 0

        for index, ratio_label in enumerate(
            ratio_labels
        ):
            current_ratio = aspect_ratio_options[
                ratio_label
            ]

            if current_ratio == recommended_ratio:
                default_ratio_index = index
                break

        selected_ratio_label = st.selectbox(
            "نسبة أبعاد الصورة",
            ratio_labels,
            index=default_ratio_index
        )

        selected_aspect_ratio = (
            aspect_ratio_options[
                selected_ratio_label
            ]
        )

        st.caption(
            f"المقاس المقترح حسب نوع التصميم: "
            f"{recommended_ratio}"
        )

        if selected_model_key in {
            "nano_banana_2",
            "nano_banana_pro"
        }:
            st.info(
                f"الجودة المستخدمة: 1K — "
                f"نسبة الأبعاد: {selected_aspect_ratio}"
            )

        elif selected_model_key == "gpt_image_2":
            selected_size = GPT_IMAGE_SIZES.get(
                selected_aspect_ratio
            )

            if selected_size:
                st.info(
                    f"الجودة المستخدمة: Medium — "
                    f"الأبعاد المتوقعة: "
                    f"{selected_size['width']} × "
                    f"{selected_size['height']}"
                )

            else:
                st.error(
                    "نسبة الأبعاد المحددة غير مدعومة "
                    "لهذا الخيار."
                )

        st.divider()

        # =================================================
        # 5. Generation Confirmation
        # =================================================

        st.subheader("5️⃣ تأكيد التوليد")

        st.warning(
            "عند الضغط على زر التوليد سيتم تنفيذ طلب فعلي "
            "وقد يتم خصم تكلفة الصورة من رصيد المنصة."
        )

        confirm_paid_generation = st.checkbox(
            "أفهم أن هذه العملية قد تستهلك من الرصيد"
        )

        generate_button = st.button(
            "✦ توليد الخلفية وحفظها",
            disabled=not confirm_paid_generation,
            use_container_width=True
        )

        if generate_button:
            fal_key = st.secrets.get(
                "FAL_KEY",
                ""
            )

            if not fal_key:
                st.error(
                    "لم يتم العثور على مفتاح التوليد "
                    "داخل ملف secrets.toml."
                )

            else:
                local_image_path = None

                with st.spinner(
                    "يتم الآن إنشاء الخلفية وحفظها..."
                ):
                    try:
                        # ---------------------------------
                        # 1. Generate image
                        # ---------------------------------

                        generation_result = generate_image(
                            fal_key=fal_key,
                            model_key=selected_model_key,
                            main_prompt=selected_prompt[
                                "main_prompt"
                            ],
                            prohibition_prompt=selected_prompt[
                                "prohibition_prompt"
                            ],
                            aspect_ratio=selected_aspect_ratio
                        )

                        image_content_type = (
                            generation_result.get(
                                "content_type"
                            )
                            or "image/png"
                        )

                        # ---------------------------------
                        # 2. Save image locally
                        # ---------------------------------

                        local_image_path = save_image_from_url(
                            image_url=generation_result[
                                "image_url"
                            ],
                            project_id=selected_project_id,
                            content_type=image_content_type
                        )

                        # ---------------------------------
                        # 3. Save image information
                        # ---------------------------------

                        saved_image_id = save_generated_image(
                            project_id=selected_project_id,
                            prompt_id=selected_prompt["id"],
                            model_key=generation_result[
                                "model_key"
                            ],
                            model_id=generation_result[
                                "model_id"
                            ],
                            model_name=generation_result[
                                "model_name"
                            ],
                            aspect_ratio=generation_result[
                                "aspect_ratio"
                            ],
                            image_path=local_image_path,
                            original_url=generation_result[
                                "image_url"
                            ],
                            width=generation_result.get(
                                "width"
                            ),
                            height=generation_result.get(
                                "height"
                            ),
                            content_type=image_content_type
                        )

                        absolute_image_path = (
                            get_absolute_image_path(
                                local_image_path
                            )
                        )

                        saved_generation = {
                            **generation_result,
                            "image_id": saved_image_id,
                            "local_image_path": (
                                local_image_path
                            ),
                            "absolute_image_path": str(
                                absolute_image_path
                            ),
                            "content_type": (
                                image_content_type
                            )
                        }

                        st.session_state[
                            "latest_generation"
                        ] = saved_generation

                        st.session_state[
                            "latest_generation_project_id"
                        ] = selected_project_id

                        st.session_state[
                            "latest_generation_prompt_id"
                        ] = selected_prompt["id"]

                        st.success(
                            "✅ تم توليد الخلفية وحفظها بنجاح."
                        )

                    except (
                        ValueError,
                        FalImageGenerationError,
                        ImageStorageError
                    ) as error:
                        st.error(
                            "حدث خطأ أثناء توليد أو حفظ الصورة:"
                        )

                        st.code(
                            str(error)
                        )

                    except Exception as error:
                        if local_image_path:
                            try:
                                delete_local_image(
                                    local_image_path
                                )

                            except ImageStorageError:
                                pass

                        st.error(
                            "حدث خطأ غير متوقع:"
                        )

                        st.code(
                            str(error)
                        )

        # =================================================
        # Latest Generated Image
        # =================================================

        generation_result = st.session_state.get(
            "latest_generation"
        )

        generation_project_id = (
            st.session_state.get(
                "latest_generation_project_id"
            )
        )

        generation_prompt_id = (
            st.session_state.get(
                "latest_generation_prompt_id"
            )
        )

        if (
            generation_result
            and generation_project_id
            == selected_project_id
            and generation_prompt_id
            == selected_prompt["id"]
        ):
            st.divider()

            st.subheader("✦ النتيجة النهائية")

            absolute_image_path = Path(
                generation_result[
                    "absolute_image_path"
                ]
            )

            if absolute_image_path.exists():
                # أعمدة جانبية فارغة حتى لا تظهر الصورة ضخمة
                preview_space1, preview_col, preview_space2 = (
                    st.columns(
                        [1, 1.5, 1]
                    )
                )

                with preview_col:
                    with st.container(border=True):
                        st.image(
                            str(absolute_image_path),
                            caption=(
                                f"{generation_result['model_name']} — "
                                f"{generation_result['aspect_ratio']}"
                            ),
                            use_container_width=True
                        )

                st.write("")

                info_col1, info_col2, info_col3 = (
                    st.columns(3)
                )

                with info_col1:
                    st.metric(
                        "رقم الصورة",
                        generation_result["image_id"]
                    )

                with info_col2:
                    st.metric(
                        "نسبة الأبعاد",
                        generation_result[
                            "aspect_ratio"
                        ]
                    )

                with info_col3:
                    width = generation_result.get(
                        "width"
                    )

                    height = generation_result.get(
                        "height"
                    )

                    if width and height:
                        image_dimensions = (
                            f"{width} × {height}"
                        )

                    else:
                        image_dimensions = "غير متوفرة"

                    st.metric(
                        "الأبعاد الفعلية",
                        image_dimensions
                    )

                st.caption(
                    f"تم حفظ الصورة في: "
                    f"{generation_result['local_image_path']}"
                )

                with open(
                    absolute_image_path,
                    "rb"
                ) as image_file:
                    image_bytes = image_file.read()

                download_col1, download_col2, download_col3 = (
                    st.columns(
                        [1, 1.5, 1]
                    )
                )

                with download_col2:
                    st.download_button(
                        "⬇️ تنزيل الصورة",
                        data=image_bytes,
                        file_name=absolute_image_path.name,
                        mime=(
                            generation_result.get(
                                "content_type"
                            )
                            or "image/png"
                        ),
                        use_container_width=True
                    )

                st.success(
                    "الصورة محفوظة داخل مكتبة المشروع، "
                    "ويمكنك الرجوع إليها من سجل الصور."
                )

            else:
                st.error(
                    "لم يتم العثور على ملف الصورة "
                    "داخل مجلد generated_images."
                )